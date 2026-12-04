from sqlalchemy import Column, Integer, String, Text, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class CropListing(Base):
    __tablename__ = "crop_listings"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    crop = Column(String(100), nullable=False, index=True)
    location = Column(String(150), nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    price_per_quintal = Column(Float, nullable=False)
    quality = Column(String(50), nullable=False, default="Standard")
    harvest_date = Column(Date, nullable=False)
    description = Column(Text, nullable=False, default="")
    status = Column(String(20), nullable=False, default="Available")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    enquiries = relationship(
        "CropEnquiry",
        back_populates="listing",
        cascade="all, delete-orphan"
    )


class CropEnquiry(Base):
    __tablename__ = "crop_enquiries"

    id = Column(Integer, primary_key=True, index=True)
    listing_id = Column(Integer, ForeignKey("crop_listings.id"), nullable=False, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    farmer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    offer_price = Column(Float, nullable=True)
    message = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="Pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    listing = relationship("CropListing", back_populates="enquiries")
