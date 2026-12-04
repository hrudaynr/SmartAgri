from typing import Optional
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.labour_models import Labourer, HiringRequest
from app.auth_models import User
from app.auth_routes import get_current_user, require_role
from app.labour_schemas import (
    LabourerCreate,
    LabourerResponse,
    LabourerUpdate,
    HiringRequestCreate,
    HiringRequestResponse,
    HiringRequestStatusUpdate,
)

router = APIRouter(
    prefix="/api/labourers",
    tags=["Labour Marketplace"],
)


# ==========================================
# LABOURER MANAGEMENT
# ==========================================

# Worker profiles are created through POST /api/auth/register.
# Do not expose an unauthenticated duplicate worker-registration route.


@router.get("/", response_model=list[LabourerResponse])
def get_labourers(
    state: Optional[str] = None,
    district: Optional[str] = None,
    skill: Optional[str] = None,
    available: Optional[bool] = None,
    min_wage: Optional[float] = Query(default=None, ge=0),
    max_wage: Optional[float] = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    query = db.query(Labourer)

    if state:
        query = query.filter(Labourer.state.ilike(state.strip()))
    if district:
        query = query.filter(Labourer.district.ilike(district.strip()))
    if skill:
        query = query.filter(Labourer.skills.ilike(f"%{skill.strip()}%"))
    if available is not None:
        query = query.filter(Labourer.availability == available)
    if min_wage is not None:
        query = query.filter(Labourer.daily_wage >= min_wage)
    if max_wage is not None:
        query = query.filter(Labourer.daily_wage <= max_wage)

    return query.order_by(Labourer.id.desc()).all()


@router.get("/{labourer_id}", response_model=LabourerResponse)
def get_labourer(
    labourer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    labourer = db.query(Labourer).filter(
        Labourer.id == labourer_id
    ).first()

    if not labourer:
        raise HTTPException(status_code=404, detail="Labourer not found")

    # Farmers may view worker profiles. Workers may view only their own.
    if current_user.role == "worker" and current_user.labourer_id != labourer.id:
        raise HTTPException(status_code=403, detail="You can only view your own worker profile.")

    if current_user.role not in ("farmer", "worker"):
        raise HTTPException(status_code=403, detail="You do not have permission.")

    return labourer


@router.patch("/{labourer_id}", response_model=LabourerResponse)
def update_labourer(
    labourer_id: int,
    updated_data: LabourerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("worker")),
):
    if current_user.labourer_id != labourer_id:
        raise HTTPException(status_code=403, detail="You can only update your own worker profile.")

    labourer = db.query(Labourer).filter(
        Labourer.id == labourer_id
    ).first()

    if not labourer:
        raise HTTPException(status_code=404, detail="Labourer not found")

    update_fields = updated_data.model_dump(exclude_unset=True)

    # The worker account identity is managed by authentication, not this profile endpoint.
    update_fields.pop("phone", None)
    update_fields.pop("name", None)

    for field, value in update_fields.items():
        setattr(labourer, field, value)

    try:
        db.commit()
        db.refresh(labourer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="The worker profile could not be updated because of a conflicting value.",
        )

    return labourer


# Deletion is intentionally not exposed to farmers or workers.
# Add a separately authenticated administrator role before implementing deletion.


# ==========================================
# HIRING REQUEST MANAGEMENT
# ==========================================

@router.post(
    "/hiring-requests/",
    response_model=HiringRequestResponse,
    status_code=201,
)
@router.post(
    "/hiring-requests/",
    response_model=HiringRequestResponse,
    status_code=201,
)
def create_hiring_request(
    request_data: HiringRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    labourer = db.query(Labourer).filter(
        Labourer.id == request_data.labourer_id
    ).first()

    if not labourer:
        raise HTTPException(
            status_code=404,
            detail="Labourer not found"
        )

    if not labourer.availability:
        raise HTTPException(
            status_code=409,
            detail="This labourer is currently unavailable."
        )

    if request_data.work_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Work date cannot be in the past."
        )

    new_request = HiringRequest(
        labourer_id=request_data.labourer_id,
        farmer_user_id=current_user.id,
        farmer_name=current_user.name,
        work_description=request_data.work_description,
        work_date=request_data.work_date,
        status="Pending",
    )

    try:
        db.add(new_request)
        db.commit()
        db.refresh(new_request)

        return new_request

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create hiring request."
        )
@router.get(
    "/hiring-requests/",
    response_model=list[HiringRequestResponse],
)
def get_hiring_requests(
    labourer_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(HiringRequest)

    if current_user.role == "worker":
        if current_user.labourer_id is None:
            raise HTTPException(status_code=403, detail="Worker profile is not linked to this account.")
        query = query.filter(HiringRequest.labourer_id == current_user.labourer_id)

    elif current_user.role == "farmer":
        query = query.filter(HiringRequest.farmer_user_id == current_user.id)

    else:
        raise HTTPException(status_code=403, detail="You do not have permission.")

    # Optional filters can narrow the user's own results, never broaden them.
    if labourer_id is not None:
        query = query.filter(HiringRequest.labourer_id == labourer_id)

    if status:
        allowed_statuses = ["Pending", "Accepted", "Rejected", "Completed"]
        if status not in allowed_statuses:
            raise HTTPException(status_code=400, detail="Invalid request status.")
        query = query.filter(HiringRequest.status == status)

    return query.order_by(HiringRequest.id.desc()).all()


@router.get(
    "/hiring-requests/{request_id}",
    response_model=HiringRequestResponse,
)
def get_hiring_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hiring_request = db.query(HiringRequest).filter(
        HiringRequest.id == request_id
    ).first()

    if not hiring_request:
        raise HTTPException(status_code=404, detail="Hiring request not found")

    if current_user.role == "worker":
        allowed = current_user.labourer_id == hiring_request.labourer_id
    elif current_user.role == "farmer":
        allowed = current_user.id == hiring_request.farmer_user_id
    else:
        allowed = False

    if not allowed:
        raise HTTPException(status_code=403, detail="You cannot access this hiring request.")

    return hiring_request


@router.patch(
    "/hiring-requests/{request_id}/status",
    response_model=HiringRequestResponse,
)
def update_hiring_request_status(
    request_id: int,
    data: HiringRequestStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("worker")),
):
    hiring_request = db.query(HiringRequest).filter(
        HiringRequest.id == request_id
    ).first()

    if not hiring_request:
        raise HTTPException(status_code=404, detail="Hiring request not found")

    if current_user.labourer_id != hiring_request.labourer_id:
        raise HTTPException(
            status_code=403,
            detail="You can only update requests assigned to your worker account.",
        )

    labourer = db.query(Labourer).filter(
        Labourer.id == hiring_request.labourer_id
    ).first()

    if not labourer:
        raise HTTPException(status_code=404, detail="Assigned labourer not found")

    new_status = data.status

    if hiring_request.status in ["Rejected", "Completed"]:
        raise HTTPException(status_code=409, detail="This request is already closed.")

    if new_status == "Accepted":
        if hiring_request.status != "Pending":
            raise HTTPException(status_code=409, detail="Only pending requests can be accepted.")
        if not labourer.availability:
            raise HTTPException(status_code=409, detail="Labourer is currently unavailable.")
        labourer.availability = False

    elif new_status == "Rejected":
        if hiring_request.status != "Pending":
            raise HTTPException(status_code=409, detail="Only pending requests can be rejected.")

    elif new_status == "Completed":
        if hiring_request.status != "Accepted":
            raise HTTPException(status_code=409, detail="Only accepted requests can be completed.")
        labourer.availability = True

    else:
        raise HTTPException(status_code=400, detail="Invalid request status.")

    hiring_request.status = new_status
    db.commit()
    db.refresh(hiring_request)
    return hiring_request
