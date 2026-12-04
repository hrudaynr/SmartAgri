import os
import hmac
from typing import Optional

import razorpay
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.auth_routes import require_role
from app.order_models import CropOrder
from app.payment_models import CropPayment

router = APIRouter(prefix="/api/payments", tags=["Razorpay Payments"])


def get_razorpay_client():
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_id or not key_secret:
        raise HTTPException(
            status_code=503,
            detail="Razorpay is not configured. Add RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET to the backend environment."
        )
    return razorpay.Client(auth=(key_id, key_secret)), key_id


class VerifyPaymentBody(BaseModel):
    order_id: int
    razorpay_order_id: str = Field(min_length=5)
    razorpay_payment_id: str = Field(min_length=5)
    razorpay_signature: str = Field(min_length=20)


@router.post("/create-order/{order_id}")
def create_payment_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    order = db.query(CropOrder).filter(CropOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Crop order not found.")
    if order.buyer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the buyer can pay for this order.")
    if order.status == "Cancelled":
        raise HTTPException(status_code=400, detail="Cancelled orders cannot be paid.")
    if order.status == "Delivered":
        raise HTTPException(status_code=400, detail="This order is already delivered.")

    existing = db.query(CropPayment).filter(CropPayment.order_id == order.id).first()
    if existing and existing.status == "Paid":
        raise HTTPException(status_code=409, detail="This order has already been paid.")

    client, key_id = get_razorpay_client()
    amount_paise = int(round(order.total_amount * 100))

    if existing and existing.status != "Paid":
        return {
            "payment_record_id": existing.id,
            "razorpay_key_id": key_id,
            "razorpay_order_id": existing.razorpay_order_id,
            "amount": existing.amount_paise,
            "currency": existing.currency,
            "order_id": order.id,
            "crop": _crop_name(db, order.listing_id),
        }

    try:
        rz_order = client.order.create(data={
            "amount": amount_paise,
            "currency": "INR",
            "receipt": f"crop-order-{order.id}",
            "notes": {"crop_order_id": str(order.id), "buyer_id": str(current_user.id)},
        })
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Razorpay order creation failed: {str(exc)}")

    payment = CropPayment(
        order_id=order.id,
        buyer_id=order.buyer_id,
        farmer_id=order.farmer_id,
        razorpay_order_id=rz_order["id"],
        amount_paise=amount_paise,
        currency="INR",
        status="Created",
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
        "payment_record_id": payment.id,
        "razorpay_key_id": key_id,
        "razorpay_order_id": payment.razorpay_order_id,
        "amount": payment.amount_paise,
        "currency": payment.currency,
        "order_id": order.id,
        "crop": _crop_name(db, order.listing_id),
    }


def _crop_name(db: Session, listing_id: int) -> str:
    from app.crop_market_models import CropListing
    listing = db.query(CropListing).filter(CropListing.id == listing_id).first()
    return listing.crop if listing else "Crop order"


@router.post("/verify")
def verify_payment(
    body: VerifyPaymentBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    payment = db.query(CropPayment).filter(
        CropPayment.order_id == body.order_id
    ).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment attempt not found.")
    if payment.buyer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only the buyer can verify this payment.")
    if payment.razorpay_order_id != body.razorpay_order_id:
        raise HTTPException(status_code=400, detail="Razorpay order ID does not match our records.")
    if payment.status == "Paid":
        return {"status": "Paid", "message": "This order is already paid."}

    client, _ = get_razorpay_client()
    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": payment.razorpay_order_id,
            "razorpay_payment_id": body.razorpay_payment_id,
            "razorpay_signature": body.razorpay_signature,
        })
        gateway_payment = client.payment.fetch(body.razorpay_payment_id)
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Payment signature verification failed.")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to verify payment with Razorpay: {str(exc)}")

    if gateway_payment.get("order_id") != payment.razorpay_order_id:
        raise HTTPException(status_code=400, detail="Payment does not belong to this Razorpay order.")
    if int(gateway_payment.get("amount", -1)) != payment.amount_paise:
        raise HTTPException(status_code=400, detail="Payment amount does not match the order amount.")

    payment.razorpay_payment_id = body.razorpay_payment_id
    gateway_status = gateway_payment.get("status", "authorized")
    if gateway_status == "captured":
        payment.status = "Paid"
    else:
        payment.status = "Authorized" if gateway_status == "authorized" else gateway_status.title()

    db.commit()
    db.refresh(payment)
    return {
        "status": payment.status,
        "message": "Payment captured successfully." if payment.status == "Paid"
                   else f"Payment verified. Current gateway status: {gateway_status}.",
        "payment_id": payment.razorpay_payment_id,
        "order_id": payment.order_id,
    }


@router.get("/order/{order_id}")
def get_order_payment(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("farmer")),
):
    order = db.query(CropOrder).filter(CropOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Crop order not found.")
    if current_user.id not in (order.buyer_id, order.farmer_id):
        raise HTTPException(status_code=403, detail="You are not part of this order.")
    payment = db.query(CropPayment).filter(CropPayment.order_id == order_id).first()
    if not payment:
        return {"order_id": order_id, "status": "Unpaid", "amount": order.total_amount, "currency": "INR"}
    return {
        "order_id": order_id,
        "status": payment.status,
        "amount": payment.amount_paise / 100,
        "currency": payment.currency,
        "razorpay_payment_id": payment.razorpay_payment_id,
    }
