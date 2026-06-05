from pydantic import BaseModel, EmailStr, Field, validator
from datetime import date, datetime
from typing import Optional
from models import TransportType, PaymentMethod, ApplicationStatus

# ----- Схемы для пользователей -----
class UserCreate(BaseModel):
    login: str = Field(..., min_length=6, pattern="^[a-zA-Z0-9]+$")
    password: str = Field(..., min_length=8)
    full_name: str
    birth_date: date
    phone: str
    email: EmailStr

    @validator('birth_date', pre=True)
    def parse_birth_date(cls, v):
        if isinstance(v, str):
            # Ожидаем формат YYYY-MM-DD
            try:
                return date.fromisoformat(v)
            except ValueError:
                raise ValueError('Дата должна быть в формате ГГГГ-ММ-ДД')
        return v

class UserLogin(BaseModel):
    login: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

# ----- Схемы для заявок -----
class ApplicationCreate(BaseModel):
    transport_type: TransportType
    start_date: date
    payment_method: PaymentMethod

class ApplicationOut(BaseModel):
    id: int
    transport_type: TransportType
    start_date: date
    payment_method: PaymentMethod
    status: ApplicationStatus
    created_at: datetime
    review_text: Optional[str] = None

    class Config:
        from_attributes = True   # вместо orm_mode

class ReviewCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=500)