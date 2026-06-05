from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from database import SessionLocal
from models import Application, ApplicationStatus, User
from schemas import ApplicationOut
from auth import get_current_admin
from typing import Optional

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/applications", response_model=dict)
def get_applications(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    status: Optional[ApplicationStatus] = None,
    transport: Optional[str] = None,
    sort_by: str = Query("created_at", regex="^(created_at|start_date)$"),
    order: str = Query("desc", regex="^(asc|desc)$"),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Application)
    if status:
        query = query.filter(Application.status == status)
    if transport:
        query = query.filter(Application.transport_type == transport)
    if sort_by == "created_at":
        order_func = desc if order == "desc" else asc
        query = query.order_by(order_func(Application.created_at))
    else:
        order_func = desc if order == "desc" else asc
        query = query.order_by(order_func(Application.start_date))
    total = query.count()
    apps = query.offset((page-1)*per_page).limit(per_page).all()
    return {
        "total": total,
        "page": page,
        "per_page": per_page,
        "items": apps
    }

@router.patch("/applications/{app_id}/status")
def change_status(app_id: int, new_status: ApplicationStatus, admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    app = db.query(Application).filter(Application.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    app.status = new_status
    db.commit()
    return {"message": "Статус обновлён"}