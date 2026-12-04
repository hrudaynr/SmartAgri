from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.crop_market_models import CropListing, CropEnquiry
from app.order_models import CropOrder
from app.auth_routes import get_current_user, require_role

router = APIRouter(
    prefix="/api/marketplace",
    tags=["Farmer-Buyer Marketplace"]
)


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class CropListingCreate(BaseModel):
    crop: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=150)
    quantity: float = Field(gt=0)
    price: float = Field(gt=0)
    quality: str = Field(default="Standard", min_length=2, max_length=50)
    harvest_date: date
    description: str = Field(default="", max_length=2000)


class EnquiryCreate(BaseModel):
    listing_id: int
    offer_price: Optional[float] = Field(default=None, gt=0)
    message: str = Field(min_length=2, max_length=2000)


# --------------------------------------------------
# RESPONSE HELPERS
# --------------------------------------------------

def listing_output(item: CropListing, farmer_name: str):
    return {
        "id": item.id,
        "farmer_id": item.farmer_id,
        "farmer": farmer_name,
        "crop": item.crop,
        "location": item.location,
        "quantity": item.quantity,
        "price": item.price_per_quintal,
        "quality": item.quality,
        "harvest_date": item.harvest_date.isoformat(),
        "description": item.description,
        "status": item.status,
    }


def enquiry_output(
    item: CropEnquiry,
    listing: CropListing,
    buyer_name: str,
    farmer_name: str
):
    return {
        "id": item.id,
        "listing_id": item.listing_id,
        "crop": listing.crop,
        "buyer_id": item.buyer_id,
        "buyer": buyer_name,
        "farmer_id": item.farmer_id,
        "farmer": farmer_name,
        "offer_price": item.offer_price,
        "message": item.message,
        "status": item.status,
        "created_at": (
            item.created_at.isoformat()
            if item.created_at else None
        ),
    }


# --------------------------------------------------
# CROP LISTINGS
# --------------------------------------------------

@router.get("/listings")
def get_listings(
    search: Optional[str] = Query(default=None, max_length=100),
    location: Optional[str] = Query(default=None, max_length=150),
    sort: str = Query(default="default"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(
        CropListing, User.name
    ).join(
        User, CropListing.farmer_id == User.id
    ).filter(
        CropListing.status == "Available"
    )

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            (CropListing.crop.ilike(term)) |
            (User.name.ilike(term))
        )

    if location and location.strip():
        query = query.filter(
            CropListing.location.ilike(
                f"%{location.strip()}%"
            )
        )

    rows = query.all()

    if sort == "low":
        rows.sort(key=lambda row: row[0].price_per_quintal)

    elif sort == "high":
        rows.sort(
            key=lambda row: row[0].price_per_quintal,
            reverse=True
        )

    elif sort == "quantity":
        rows.sort(
            key=lambda row: row[0].quantity,
            reverse=True
        )

    elif sort != "default":
        raise HTTPException(
            status_code=400,
            detail="Invalid sort option."
        )

    return [
        listing_output(item, farmer_name)
        for item, farmer_name in rows
    ]


@router.post("/listings")
def create_listing(
    data: CropListingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    item = CropListing(
        farmer_id=current_user.id,
        crop=data.crop.strip(),
        location=data.location.strip(),
        quantity=data.quantity,
        price_per_quintal=data.price,
        quality=data.quality.strip(),
        harvest_date=data.harvest_date,
        description=data.description.strip(),
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return listing_output(item, current_user.name)


@router.get("/my-listings")
def my_listings(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    rows = db.query(
        CropListing, User.name
    ).join(
        User, CropListing.farmer_id == User.id
    ).filter(
        CropListing.farmer_id == current_user.id
    ).order_by(
        CropListing.created_at.desc()
    ).all()

    return [
        listing_output(item, farmer_name)
        for item, farmer_name in rows
    ]


# --------------------------------------------------
# CREATE ENQUIRY
# --------------------------------------------------

@router.post("/enquiries")
def create_enquiry(
    data: EnquiryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    listing = db.query(CropListing).filter(
        CropListing.id == data.listing_id
    ).first()

    if not listing or listing.status != "Available":
        raise HTTPException(
            status_code=404,
            detail="Crop listing is unavailable."
        )

    if listing.farmer_id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot send an enquiry for your own listing."
        )

    enquiry = CropEnquiry(
        listing_id=listing.id,
        buyer_id=current_user.id,
        farmer_id=listing.farmer_id,
        offer_price=data.offer_price,
        message=data.message.strip(),
    )

    db.add(enquiry)
    db.commit()
    db.refresh(enquiry)

    farmer = db.query(User).filter(
        User.id == listing.farmer_id
    ).first()

    return enquiry_output(
        enquiry,
        listing,
        current_user.name,
        farmer.name if farmer else "Farmer"
    )


# --------------------------------------------------
# SENT ENQUIRIES
# --------------------------------------------------

@router.get("/enquiries/sent")
def sent_enquiries(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    rows = db.query(
        CropEnquiry,
        CropListing,
        User.name
    ).join(
        CropListing,
        CropEnquiry.listing_id == CropListing.id
    ).join(
        User,
        CropEnquiry.farmer_id == User.id
    ).filter(
        CropEnquiry.buyer_id == current_user.id
    ).order_by(
        CropEnquiry.created_at.desc()
    ).all()

    return [
        enquiry_output(
            enquiry,
            listing,
            current_user.name,
            farmer_name
        )
        for enquiry, listing, farmer_name in rows
    ]


# --------------------------------------------------
# RECEIVED ENQUIRIES
# --------------------------------------------------

@router.get("/enquiries/received")
def received_enquiries(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    rows = db.query(
        CropEnquiry,
        CropListing,
        User.name
    ).join(
        CropListing,
        CropEnquiry.listing_id == CropListing.id
    ).join(
        User,
        CropEnquiry.buyer_id == User.id
    ).filter(
        CropEnquiry.farmer_id == current_user.id
    ).order_by(
        CropEnquiry.created_at.desc()
    ).all()

    return [
        enquiry_output(
            enquiry,
            listing,
            buyer_name,
            current_user.name
        )
        for enquiry, listing, buyer_name in rows
    ]


# --------------------------------------------------
# UPDATE ENQUIRY STATUS + AUTOMATIC ORDER CREATION
# --------------------------------------------------

@router.patch("/enquiries/{enquiry_id}")
def update_enquiry_status(
    enquiry_id: int,
    status: str = Query(
        ...,
        pattern="^(Accepted|Rejected|Completed)$"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    enquiry = db.query(CropEnquiry).filter(
        CropEnquiry.id == enquiry_id
    ).first()

    if not enquiry:
        raise HTTPException(
            status_code=404,
            detail="Enquiry not found."
        )

    if enquiry.farmer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Only the crop owner can update this enquiry."
        )

    allowed = {
        "Pending": {"Accepted", "Rejected"},
        "Accepted": {"Completed"},
    }

    if status not in allowed.get(enquiry.status, set()):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change enquiry from {enquiry.status} to {status}."
        )

    listing = db.query(CropListing).filter(
        CropListing.id == enquiry.listing_id
    ).first()

    if not listing:
        raise HTTPException(
            status_code=404,
            detail="Crop listing not found."
        )

    buyer = db.query(User).filter(
        User.id == enquiry.buyer_id
    ).first()

    # ----------------------------------------------
    # ACCEPT ENQUIRY: CREATE ORDER
    # ----------------------------------------------

    if status == "Accepted":

        if listing.status != "Available":
            raise HTTPException(
                status_code=400,
                detail="This crop listing is no longer available."
            )

        existing_order = db.query(CropOrder).filter(
            CropOrder.enquiry_id == enquiry.id
        ).first()

        if not existing_order:

            quantity = listing.quantity

            price = (
                enquiry.offer_price
                if enquiry.offer_price is not None
                else listing.price_per_quintal
            )

            total_amount = (quantity / 100) * price

            order = CropOrder(
                enquiry_id=enquiry.id,
                listing_id=listing.id,
                buyer_id=enquiry.buyer_id,
                farmer_id=enquiry.farmer_id,
                quantity_kg=quantity,
                price_per_quintal=price,
                total_amount=total_amount,
                status="Confirmed"
            )

            db.add(order)

        listing.status = "Reserved"

    # ----------------------------------------------
    # COMPLETE ENQUIRY: UPDATE ORDER
    # ----------------------------------------------

    elif status == "Completed":

        order = db.query(CropOrder).filter(
            CropOrder.enquiry_id == enquiry.id
        ).first()

        if order:
            order.status = "Delivered"

    # ----------------------------------------------
    # REJECT ENQUIRY
    # ----------------------------------------------

    enquiry.status = status

    try:
        db.commit()
        db.refresh(enquiry)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update enquiry and create order."
        )

    return enquiry_output(
        enquiry,
        listing,
        buyer.name if buyer else "Buyer",
        current_user.name
    )
    
@router.post("/enquiries/{enquiry_id}/recover-order")
def recover_missing_order(
    enquiry_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    enquiry = db.query(CropEnquiry).filter(
        CropEnquiry.id == enquiry_id
    ).first()

    if not enquiry:
        raise HTTPException(404, "Enquiry not found.")

    if enquiry.farmer_id != current_user.id:
        raise HTTPException(403, "Only the selling farmer can recover this order.")

    if enquiry.status != "Accepted":
        raise HTTPException(400, "Only accepted enquiries can generate orders.")

    existing = db.query(CropOrder).filter(
        CropOrder.enquiry_id == enquiry.id
    ).first()

    if existing:
        return {
            "message": "Order already exists.",
            "order_id": existing.id
        }

    listing = db.query(CropListing).filter(
        CropListing.id == enquiry.listing_id
    ).first()

    if not listing:
        raise HTTPException(404, "Crop listing not found.")

    buyer = db.query(User).filter(
        User.id == enquiry.buyer_id
    ).first()

    if not buyer:
        raise HTTPException(404, "Buyer not found.")

    price = enquiry.offer_price or listing.price_per_quintal
    quantity = listing.quantity

    order = CropOrder(
        enquiry_id=enquiry.id,
        listing_id=listing.id,
        buyer_id=enquiry.buyer_id,
        farmer_id=enquiry.farmer_id,
        quantity_kg=quantity,
        price_per_quintal=price,
        total_amount=(quantity / 100) * price,
        status="Confirmed"
    )

    try:
        db.add(order)
        listing.status = "Reserved"
        db.commit()
        db.refresh(order)

        return {
            "message": "Order successfully recovered!",
            "order_id": order.id,
            "buyer": buyer.name,
            "crop": listing.crop,
            "total_amount": order.total_amount,
            "status": order.status
        }

    except Exception:
        db.rollback()
        raise HTTPException(500, "Failed to recover order.")