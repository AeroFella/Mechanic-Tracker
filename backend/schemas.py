from typing import Optional, Literal
from pydantic import BaseModel, ConfigDict, Field
from datetime import date

#car schema
class CarBase(BaseModel):
    manufacturer: str = Field(min_length=1, max_length=30)
    model: str = Field(min_length=1, max_length=50)
    year: Optional[int] = Field(default=None, ge=1900, le=date.today().year +1)
    registration_number: str = Field(min_length=1, max_length=20)
    fuel: Optional[Literal["Petrol", "Diesel", "Hybrid", "Electric"]]=None
    mileage: Optional[int] = Field(default=None, ge=1, le=1000_000)
    displacement: Optional[float] = Field(default=None, gt=0, le=20)

class CarCreate(CarBase):
    pass

class Car(CarBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

#task schema
class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    priority: Literal["low", "medium", "high"] = "medium"
    price: Optional[float] = Field(default=None, ge=0)
    hours: Optional[float] = Field(default=None, ge=0, le=500)

class TaskCreate(TaskBase):
    pass

class Task(TaskBase):
    id: int
    car_id: int
    completed: bool
    model_config = ConfigDict(from_attributes=True)

#Invoice schema
class InvoiceRates(BaseModel):
    hourly_rate: float = Field(ge=0, le=1000)
    vat: float = Field(ge=0, le=100)