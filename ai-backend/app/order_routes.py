from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.order_models import CropOrder
from app.crop_market_models import CropListing
from app.auth_routes import require_role

router = APIRouter(prefix="/api/orders", tags=["Crop Order Management"])


def order_output(order: CropOrder, listing: CropListing, buyer_name: str, farmer_name: str):
    return {
        "id": order.id,
        "enquiry_id": order.enquiry_id,
        "listing_id": order.listing_id,
        "crop": listing.crop,
        "buyer_id": order.buyer_id,
        "buyer": buyer_name,
        "farmer_id": order.farmer_id,
        "farmer": farmer_name,
        "quantity_kg": order.quantity_kg,
        "price_per_quintal": order.price_per_quintal,
        "total_amount": order.total_amount,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
    }


def serialize_rows(db: Session, rows):
    result = []
    for order in rows:
        listing = db.query(CropListing).filter(CropListing.id == order.listing_id).first()
        buyer = db.query(User).filter(User.id == order.buyer_id).first()
        farmer = db.query(User).filter(User.id == order.farmer_id).first()
        if listing:
            result.append(order_output(
                order, listing,
                buyer.name if buyer else "Buyer",
                farmer.name if farmer else "Farmer"
            ))
    return result


@router.get("/buyer")
def buyer_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    rows = db.query(CropOrder).filter(
        CropOrder.buyer_id == current_user.id
    ).order_by(CropOrder.created_at.desc()).all()
    return serialize_rows(db, rows)


@router.get("/farmer")
def farmer_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    rows = db.query(CropOrder).filter(
        CropOrder.farmer_id == current_user.id
    ).order_by(CropOrder.created_at.desc()).all()
    return serialize_rows(db, rows)


@router.patch("/{order_id}/status")
def update_order_status(
    order_id: int,
    status: str = Query(..., pattern="^(Processing|Ready for Delivery|Delivered|Cancelled)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    order = db.query(CropOrder).filter(CropOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found.")

    if order.farmer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the selling farmer can update this order.")

    allowed = {
        "Confirmed": {"Processing", "Cancelled"},
        "Processing": {"Ready for Delivery", "Cancelled"},
        "Ready for Delivery": {"Delivered"},
    }
    if status not in allowed.get(order.status, set()):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change order from {order.status} to {status}."
        )

    order.status = status
    db.commit()
    db.refresh(order)
    return serialize_rows(db, [order])[0]
