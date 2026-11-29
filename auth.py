from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from deps import get_current_user
from models import User
from schemas import Token, UserCreate, UserOut
from security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    email=data.email.lower()
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        raise HTTPException(
            status_code=409,
            message="Email already registered"
        )

    user=User(email=email, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login", response_model=UserOut, status_code=201)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user=db.scalar(select(User).where(User.email==form.email.lower()))
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            details="Incorrect email or password.",
            headers={"WWW-Authenticate":"Bearer"}
        )
    return Token(access_token=create_access_token(user.id), token_type="bearer")

@router.get("me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user