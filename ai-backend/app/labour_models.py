from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    Date,
    ForeignKey,
    Text
)

from sqlalchemy.orm import relationship

from app.database import Base


# ==========================================
# LABOURER TABLE
# ==========================================

class Labourer(Base):
    __tablename__ = "labourers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=False, unique=True)

    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    village = Column(String(100), nullable=False)

    skills = Column(Text, nullable=False)

    experience = Column(Integer, default=0)
    daily_wage = Column(Float, nullable=False)

    availability = Column(Boolean, default=True)

    requests = relationship(
        "HiringRequest",
        back_populates="labourer",
        cascade="all, delete-orphan"
    )


# ==========================================
# HIRING REQUEST TABLE
# ==========================================

class HiringRequest(Base):
    __tablename__ = "hiring_requests"

    id = Column(Integer, primary_key=True, index=True)

    labourer_id = Column(
        Integer,
        ForeignKey("labourers.id"),
        nullable=False
    )

    # Farmer account ownership
    farmer_user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    # Farmer details
    farmer_name = Column(
        String(100),
        nullable=False
    )

    work_description = Column(
        Text,
        nullable=False
    )

    work_date = Column(
        Date,
        nullable=False
    )

    status = Column(
        String(20),
        default="Pending"
    )

    # Labourer relationship
    labourer = relationship(
        "Labourer",
        back_populates="requests"
    )