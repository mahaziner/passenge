from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Application, User, ApplicationStatus, Review
from schemas import ApplicationCreate, ApplicationOut, ReviewCreate
from auth import get_current_user

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/new", response_model=ApplicationOut)
def create_application(
    app_data: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_app = Application(
        user_id=current_user.id,
        transport_type=app_data.transport_type,
        start_date=app_data.start_date,
        payment_method=app_data.payment_method,
        status=ApplicationStatus.NEW
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app

@router.get("/my", response_model=list[ApplicationOut])
def my_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    apps = db.query(Application).filter(Application.user_id == current_user.id).all()
    result = []
    for a in apps:
        review = db.query(Review).filter(Review.application_id == a.id).first()
        result.append({
            "id": a.id,
            "transport_type": a.transport_type,
            "start_date": a.start_date,
            "payment_method": a.payment_method,
            "status": a.status,
            "created_at": a.created_at,
            "review_text": review.text if review else None
        })
    return result

@router.post("/review/{app_id}")
def add_review(app_id: int, review_data: ReviewCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.id == app_id, Application.user_id == current_user.id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    if application.status != ApplicationStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Отзыв можно оставить только после завершения обучения")
    existing_review = db.query(Review).filter(Review.application_id == app_id).first()
    if existing_review:
        raise HTTPException(status_code=400, detail="Отзыв уже оставлен")
    new_review = Review(application_id=app_id, text=review_data.text)
    db.add(new_review)
    db.commit()
    return {"message": "Отзыв добавлен"}