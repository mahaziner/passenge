from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from models import User, UserRole
from schemas import UserCreate, UserLogin, Token
from auth import verify_password, get_password_hash, create_access_token

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=Token)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Проверка уникальности логина
    existing = db.query(User).filter(User.login == user.login).first()
    if existing:
        raise HTTPException(status_code=400, detail="Логин уже занят")
    
    # Хеширование пароля
    hashed = get_password_hash(user.password)
    
    # Создание пользователя
    db_user = User(
        login=user.login,
        hashed_password=hashed,
        full_name=user.full_name,
        birth_date=user.birth_date,
        phone=user.phone,
        email=user.email,
        role=UserRole.USER
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Генерация токена
    token = create_access_token({"sub": str(db_user.id)})
    return {"access_token": token}

@router.post("/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.login == user.login).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    token = create_access_token({"sub": str(db_user.id)})
    return {"access_token": token}