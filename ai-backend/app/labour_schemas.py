from datetime import date
from typing import Optional, Literal

from pydantic import BaseModel, ConfigDict, Field


# ==========================================
# LABOURER SCHEMAS
# ==========================================

class LabourerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=15)

    state: str
    district: str
    village: str

    skills: str

    experience: int = Field(default=0, ge=0)
    daily_wage: float = Field(gt=0)

    availability: bool = True


class LabourerResponse(LabourerCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class LabourerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    village: Optional[str] = None
    skills: Optional[str] = None
    experience: Optional[int] = Field(default=None, ge=0)
    daily_wage: Optional[float] = Field(default=None, gt=0)
    availability: Optional[bool] = None


# ==========================================
# HIRING REQUEST SCHEMAS
# ==========================================

class HiringRequestCreate(BaseModel):
    labourer_id: int
    work_description: str = Field(min_length=5)
    work_date: date


class HiringRequestResponse(BaseModel):
    id: int
    labourer_id: int
    farmer_name: str
    work_description: str
    work_date: date
    status: str

    model_config = ConfigDict(from_attributes=True)


class HiringRequestStatusUpdate(BaseModel):
    status: Literal["Accepted", "Rejected", "Completed"]