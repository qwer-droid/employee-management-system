from datetime import date

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

# ========== 请求模型 ==========
class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=20)
    department: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, pattern=r"^1[3-9]\d{9}$")
    email: Optional[str] = Field(None, max_length=100)
    hire_date: Optional[date] = None
    salary: Optional[float] = Field(None, gt=0)

class EmployeeCreate(EmployeeBase): pass

class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=20)
    department: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, pattern=r"^1[3-9]\d{9}$")
    email: Optional[str] = Field(None, max_length=100)
    hire_date: Optional[date] = None
    salary: Optional[float] = Field(None, gt=0)

class EmployeeResponse(EmployeeBase):
    id: int
    model_config = ConfigDict(from_attributes=True)   # 替代 orm_mode