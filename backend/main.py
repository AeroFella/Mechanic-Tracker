from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware
import logging
logging.basicConfig(filename='server.log', encoding='utf-8', level=logging.DEBUG)

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_car_or_404(car_id: int, db: Session):
    car = db.query(models.Car).filter(models.Car.id == car_id).first()
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")
    return car

#Add a car
@app.post("/cars/", response_model=schemas.Car, status_code=201)
def create_car(car: schemas.CarCreate, db: Session = Depends(get_db)):
    if db.query(models.Car).filter(models.Car.registration_number == car.registration_number).first():
        raise HTTPException(status_code=400, detail="Registration already exists")
    db_car = models.Car(**car.model_dump())
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    logging.info("Created car id=%s", db_car.id)
    return db_car

#Getting cars from db
@app.get("/cars/", response_model=list[schemas.Car])
def read_cars(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Car).offset(skip).limit(limit).all()

#Getting a cars details
@app.get("/cars/{car_id}", response_model=schemas.Car)
def read_car(car_id: int, db: Session = Depends(get_db)):
    return get_car_or_404(car_id, db)

#Edit Cars Details
@app.put("/cars/{car_id}", response_model=schemas.Car)
def update_car(car_id: int, car: schemas.CarCreate, db: Session = Depends(get_db)):
    db_car = get_car_or_404(car_id, db)
    for key, value in car.model_dump().items():
        setattr(db_car, key, value)
    db.commit()
    db.refresh(db_car)
    return db_car

#Delete Cars
@app.delete("/cars/{car_id}")
def delete_car(car_id: int, db: Session = Depends(get_db)):
    db_car = get_car_or_404(car_id, db)
    db.delete(db_car)
    db.commit()
    return {"message": "Car deleted successfully"}

#Add tasks
@app.post("/cars/{car_id}/tasks", response_model=schemas.Task, status_code=201)
def create_task(car_id: int, task: schemas.TaskCreate, db: Session = Depends(get_db)):
    get_car_or_404(car_id, db)
    db_task = models.Task(**task.model_dump(), car_id=car_id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

#Getting cars tasks
@app.get("/cars/{car_id}/tasks", response_model=list[schemas.Task])
def read_tasks(car_id: int, db: Session = Depends(get_db)):
    get_car_or_404(car_id, db)
    return db.query(models.Task).filter(models.Task.car_id == car_id).all()

#Tick box toggle 
@app.patch("/tasks/{task_id}/toggle", response_model=schemas.Task)
def toggle_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task.completed = not task.completed
    db.commit()
    db.refresh(task)
    return task

#Delete tasks
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}