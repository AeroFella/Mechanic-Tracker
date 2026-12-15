from fastapi import FastAPI, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import models, schemas
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware
import logging
import os
logging.basicConfig(filename='server.log', encoding='utf-8', level=logging.DEBUG)

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Calculating the parts cost & hours with hourly rate and vat
def calculate_invoice(tasks, hourly_rate, vat):
    parts = sum(t.get("price") or 0 for t in tasks)
    hours = sum(t.get("hours") or 0 for t in tasks)
    labour = hours * hourly_rate
    total = parts + labour
    vat_amount = total * vat / 100
    return {
        "parts": round(parts, 2),
        "labour": round(labour, 2),
        "total": round(total, 2),
        "vat_amount": round(vat_amount, 2),
        "total+vat": round(total + vat_amount, 2),
    }

#PDF Builder
def build_invoice_pdf(car, tasks, hourly_rate, vat, invoice):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    rows = [["Job", "Hours", "Parts(€)", "Labour(€)"]]
    for t in tasks:
        hours = t["hours"] or 0
        job = f"<b>{escape(t['title'])}</b>"
        if t.get("description"):
            job += f"<br/><font size=8 color='grey'>{escape(t['description'])}</font>"
        rows.append([Paragraph(job, styles["Normal"]), f"{hours:g}", f"{(t['price'] or 0):.2f}", f"{hours * hourly_rate:.2f}"])
    jobs_table = Table(rows, colWidths=[260, 60, 80, 80])
    jobs_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ]))

    totals_table = Table([
        ["Parts", f"€{invoice['parts']:.2f}"],
        [f"Labour (€{hourly_rate:.2f}/hr)", f"€{invoice['labour']:.2f}"],
        ["Subtotal", f"€{invoice['total']:.2f}"],
        [f"VAT ({vat:g}%)", f"€{invoice['vat_amount']:.2f}"],
        ["Total", f"€{invoice['total+vat']:.2f}"],
    ], colWidths=[400, 80])
    totals_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
    ]))

    details = [
        ["Registration", car.registration_number],
        ["Vehicle", f"{car.manufacturer} {car.model}"],
        ["Year", car.year or "N/A"],
        ["Fuel", car.fuel or "N/A"],
        ["Engine", f"{car.displacement:g} L" if car.displacement else "-"],
        ["Mileage", f"{car.mileage:,} km" if car.mileage else "-"],
        ["Date", f"{date.today():%d/%m/%Y}"],
    ]
    details_table = Table(details, colWidths=[100, 380])
    details_table.setStyle(TableStyle([("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")]))

    story = [
        Paragraph("Invoice", styles["Title"]),
        details_table,
        Spacer(1, 16),
        jobs_table,
        Spacer(1, 16),
        totals_table,
    ]
    doc.build(story)
    return buffer.getvalue()

#Endpoints
#DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#Error crash prevention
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

#Export car and tasks/jobs as a PDF invoice
@app.post("/cars/{car_id}/export")
def export_invoice(car_id: int, rates: schemas.InvoiceRates, db: Session = Depends(get_db)):
    car = get_car_or_404(car_id, db)
    tasks = [{"title": t.title, "description": t.description, "price": t.price, "hours": t.hours} for t in car.tasks]
    invoice = calculate_invoice(tasks, rates.hourly_rate, rates.vat)
    pdf = build_invoice_pdf(car, tasks, rates.hourly_rate, rates.vat, invoice)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="invoice_{car.registration_number}.pdf"'},
    )