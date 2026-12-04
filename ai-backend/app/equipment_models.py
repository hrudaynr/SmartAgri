from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)

    location = Column(String(150), nullable=False)

    price_per_day = Column(Float, nullable=False)

    availability = Column(Boolean, default=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    rental_requests = relationship(
        "EquipmentRentalRequest",
        back_populates="equipment",
        cascade="all, delete-orphan"
    )


class EquipmentRentalRequest(Base):
    __tablename__ = "equipment_rental_requests"

    id = Column(Integer, primary_key=True, index=True)

    equipment_id = Column(
        Integer,
        ForeignKey("equipment.id"),
        nullable=False,
        index=True
    )

    farmer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    start_date = Column(Date, nullable=False)
    rental_days = Column(Integer, nullable=False)

    estimated_cost = Column(Float, nullable=False)

    status = Column(String(20), default="Pending")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    equipment = relationship(
        "Equipment",
        back_populates="rental_requests"
    )