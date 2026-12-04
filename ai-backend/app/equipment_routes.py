from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.equipment_models import Equipment, EquipmentRentalRequest
from app.auth_routes import get_current_user, require_role


router = APIRouter(
    prefix="/api/equipment",
    tags=["Equipment Rental"]
)


# ==========================================
# PYDANTIC SCHEMAS
# ==========================================

class EquipmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=5)
    location: str = Field(min_length=2, max_length=150)
    price_per_day: float = Field(gt=0)


class RentalRequestCreate(BaseModel):
    equipment_id: int
    start_date: date
    rental_days: int = Field(ge=1, le=30)


# ==========================================
# RESPONSE HELPERS
# ==========================================

def equipment_response(item):
    return {
        "id": item.id,
        "owner_id": item.owner_id,
        "name": item.name,
        "category": item.category,
        "description": item.description,
        "location": item.location,
        "price_per_day": item.price_per_day,
        "availability": item.availability,
    }


def request_response(item):
    return {
        "id": item.id,
        "equipment_id": item.equipment_id,
        "equipment_name": item.equipment.name,
        "owner_id": item.equipment.owner_id,
        "farmer_id": item.farmer_id,
        "start_date": str(item.start_date),
        "rental_days": item.rental_days,
        "estimated_cost": item.estimated_cost,
        "status": item.status,
    }


# ==========================================
# LIST EQUIPMENT
# ==========================================

@router.get("/")
def list_equipment(
    search: Optional[str] = None,
    category: Optional[str] = None,
    location: Optional[str] = None,
    available: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(Equipment)

    if search:
        query = query.filter(
            Equipment.name.ilike(f"%{search}%")
        )

    if category and category != "All Equipment":
        query = query.filter(
            Equipment.category == category
        )

    if location:
        query = query.filter(
            Equipment.location.ilike(f"%{location}%")
        )

    if available is not None:
        query = query.filter(
            Equipment.availability == available
        )

    items = query.order_by(Equipment.id.desc()).all()

    return [equipment_response(item) for item in items]


# ==========================================
# REGISTER EQUIPMENT
# ==========================================

@router.post("/")
def create_equipment(
    data: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    equipment = Equipment(
        owner_id=current_user.id,
        name=data.name,
        category=data.category,
        description=data.description,
        location=data.location,
        price_per_day=data.price_per_day,
        availability=True,
    )

    db.add(equipment)
    db.commit()
    db.refresh(equipment)

    return equipment_response(equipment)


# ==========================================
# MY EQUIPMENT LISTINGS
# ==========================================

@router.get("/my-listings")
def my_listings(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    items = db.query(Equipment).filter(
        Equipment.owner_id == current_user.id
    ).order_by(Equipment.id.desc()).all()

    return [equipment_response(item) for item in items]


# ==========================================
# CREATE RENTAL REQUEST
# ==========================================

@router.post("/rental-requests/")
def create_rental_request(
    data: RentalRequestCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    equipment = db.query(Equipment).filter(
        Equipment.id == data.equipment_id
    ).first()

    if not equipment:
        raise HTTPException(
            status_code=404,
            detail="Equipment not found."
        )

    if equipment.owner_id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot rent your own equipment."
        )

    if not equipment.availability:
        raise HTTPException(
            status_code=400,
            detail="Equipment is currently unavailable."
        )

    if data.start_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Rental date cannot be in the past."
        )

    # Prevent duplicate active requests by the same farmer
    existing = db.query(EquipmentRentalRequest).filter(
        EquipmentRentalRequest.equipment_id == equipment.id,
        EquipmentRentalRequest.farmer_id == current_user.id,
        EquipmentRentalRequest.status.in_(["Pending", "Accepted"])
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="You already have an active request for this equipment."
        )

    total = equipment.price_per_day * data.rental_days

    rental = EquipmentRentalRequest(
        equipment_id=equipment.id,
        farmer_id=current_user.id,
        start_date=data.start_date,
        rental_days=data.rental_days,
        estimated_cost=total,
        status="Pending",
    )

    db.add(rental)
    db.commit()
    db.refresh(rental)

    return request_response(rental)


# ==========================================
# VIEW MY RENTAL REQUESTS
# ==========================================

@router.get("/rental-requests/")
def my_rental_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    requests = db.query(EquipmentRentalRequest).filter(
        EquipmentRentalRequest.farmer_id == current_user.id
    ).order_by(
        EquipmentRentalRequest.id.desc()
    ).all()

    return [request_response(item) for item in requests]


# ==========================================
# VIEW REQUESTS FOR MY EQUIPMENT
# ==========================================

@router.get("/owner-requests/")
def owner_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    requests = (
        db.query(EquipmentRentalRequest)
        .join(Equipment)
        .filter(Equipment.owner_id == current_user.id)
        .order_by(EquipmentRentalRequest.id.desc())
        .all()
    )

    return [request_response(item) for item in requests]


# ==========================================
# UPDATE RENTAL REQUEST STATUS
# ==========================================

@router.patch("/rental-requests/{request_id}")
def update_rental_status(
    request_id: int,
    status: str = Query(..., pattern="^(Accepted|Rejected|Completed)$"),
    db: Session = Depends(get_db),
    current_user=Depends(require_role("farmer")),
):
    rental = db.query(EquipmentRentalRequest).filter(
        EquipmentRentalRequest.id == request_id
    ).first()

    if not rental:
        raise HTTPException(
            status_code=404,
            detail="Rental request not found."
        )

    equipment = db.query(Equipment).filter(
        Equipment.id == rental.equipment_id
    ).first()

    if equipment.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot manage this rental request."
        )

    if status == "Accepted":
        if rental.status != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Only pending requests can be accepted."
            )

        if not equipment.availability:
            raise HTTPException(
                status_code=400,
                detail="Equipment is already unavailable."
            )

        equipment.availability = False

    elif status == "Rejected":
        if rental.status != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Only pending requests can be rejected."
            )

    elif status == "Completed":
        if rental.status != "Accepted":
            raise HTTPException(
                status_code=400,
                detail="Only accepted rentals can be completed."
            )

        equipment.availability = True

    rental.status = status

    db.commit()
    db.refresh(rental)

    return {
        "message": "Rental status updated successfully.",
        "request": request_response(rental),
        "equipment_available": equipment.availability,
    }