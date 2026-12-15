from sqlalchemy import Column, Float, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Car(Base):
    __tablename__ = "cars"
    id = Column(Integer, primary_key=True, index=True)
    manufacturer = Column(String, index=True)
    model = Column(String, index=True)
    registration_number = Column(String, index=True, unique=True)
    fuel = Column(String, index=True)
    mileage = Column(Integer, index=True)
    year = Column(Integer, index=True)
    displacement = Column(Float, index=True)
    tasks = relationship("Task", back_populates="car", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"
    id  = Column(Integer, primary_key=True, index=True)
    car_id = Column(Integer, ForeignKey("cars.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    priority = Column(String, nullable=False)
    price = Column(Float, nullable=True)
    hours = Column(Float, nullable=True)
    completed = Column(Boolean, default=False)
    car = relationship("Car", back_populates="tasks")