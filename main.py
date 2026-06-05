from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, HTMLResponse
from database import engine, SessionLocal
from models import Base, User, UserRole
from auth import get_password_hash
from datetime import date

# создаём таблицы БД
Base.metadata.create_all(bind=engine)

# инициализация админа
def init_admin():
    db = SessionLocal()
    admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
    if not admin:
        admin_user = User(
            login="Admin26",
            hashed_password=get_password_hash("Demo20"),
            full_name="Администратор",
            birth_date=date(1970, 1, 1),
            phone="+70000000000",
            email="admin@example.com",
            role=UserRole.ADMIN
        )
        db.add(admin_user)
        db.commit()
    db.close()

init_admin()

app = FastAPI(title="Пассажирам.РФ")

# монтируем статику (CSS, JS, изображения)
app.mount("/static", StaticFiles(directory="static"), name="static")

# подключаем шаблонизатор для HTML из папки templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return RedirectResponse(url="/login")

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/new_application", response_class=HTMLResponse)
async def new_app_page(request: Request):
    return templates.TemplateResponse("new_application.html", {"request": request})

@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

# --- импорт и подключение API роутеров ---
from routers import auth_router, application_router, admin_router, user_router
app.include_router(auth_router.router, prefix="/api/auth", tags=["auth"])
app.include_router(application_router.router, prefix="/api/applications", tags=["applications"])
app.include_router(admin_router.router, prefix="/api/admin", tags=["admin"])
app.include_router(user_router.router, prefix="/api/user", tags=["user"])