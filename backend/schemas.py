from typing import Optional
from pydantic import BaseModel, ConfigDict

#car schema
class CarBase(BaseModel):
    manufacturer: str
    model: str
    year: Optional[int] = None
    registration_number: str
    fuel: Optional[str] = None
    mileage: Optional[int] = None
    displacement: Optional[float] = None

class CarCreate(CarBase):
    pass

class Car(CarBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

#task schema
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    price: Optional[float] = None
    hours: Optional[float] = None

class TaskCreate(TaskBase):
    pass

class Task(TaskBase):
    id: int
    car_id: int
    completed: bool
    model_config = ConfigDict(from_attributes=True)