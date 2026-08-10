from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from config import settings
from database import get_db
from models.user import User
from models.character import Character

router = APIRouter(prefix="/auth", tags=["auth"])
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

class Register(BaseModel):
    username: str
    email: EmailStr
    password: str
    character_name: str = "Adventurer"
    character_class: str = "Novice"

class Token(BaseModel):
    access_token: str
    token_type: str

def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        uid = int(payload["sub"])
    except (JWTError, KeyError, ValueError, TypeError):
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate":"Bearer"})
    user = db.get(User, uid)
    if not user:
        raise HTTPException(401, "User not found")
    return user

@router.post("/register")
def register(data: Register, db: Session = Depends(get_db)):
    if db.query(User).filter((User.username == data.username) | (User.email == data.email)).first():
        raise HTTPException(400, "Username or email already exists")
    user = User(username=data.username, email=data.email, hashed_password=pwd.hash(data.password))
    db.add(user); db.flush()
    char = Character(user_id=user.id, name=data.character_name, character_class=data.character_class)
    db.add(char); db.commit()
    return {"message":"Account created","username":user.username}

@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not pwd.verify(form.password, user.hashed_password):
        raise HTTPException(401, "Incorrect username or password", headers={"WWW-Authenticate":"Bearer"})
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = jwt.encode({"sub":str(user.id),"exp":exp}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return {"access_token":token,"token_type":"bearer"}

@router.get("/me")
def me(user: User = Depends(current_user)):
    c = user.character
    return {"id":user.id,"username":user.username,"email":user.email,
            "character":{"name":c.name,"class":c.character_class,"level":c.level,"xp":c.xp,"gold":c.gold,"hp":c.hp,"max_hp":c.max_hp,"streak":c.streak}}
