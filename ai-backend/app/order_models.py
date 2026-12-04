from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class CropOrder(Base):
    __tablename__ = "crop_orders"

    id = Column(Integer, primary_key=True, index=True)
    enquiry_id = Column(Integer, ForeignKey("crop_enquiries.id"), nullable=False, unique=True, index=True)
    listing_id = Column(Integer, ForeignKey("crop_listings.id"), nullable=False, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    farmer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    quantity_kg = Column(Float, nullable=False)
    price_per_quintal = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String(30), nullable=False, default="Confirmed")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
