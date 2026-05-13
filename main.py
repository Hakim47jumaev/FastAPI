from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import User
from schemas import UserCreate, UserRead, LoginSchema, TokenSchema
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)
from post_rout import post_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="FastAPI JWT Auth",
    description="JWT Authentication with manual Bearer token",
    version="1.0.0"
)

app.include_router(post_router)
@app.get("/")
def home():
    return {
        "message": "FastAPI JWT Auth is running"
    }


@app.post("/register", response_model=UserRead)
def register(
    data: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.username == data.username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    existing_email = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.post("/login", response_model=TokenSchema)
def login(
    data: LoginSchema,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == data.username
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    if not verify_password(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    access_token = create_access_token(
        data={"user_id": user.id}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/me", response_model=UserRead)
def me(
    current_user: User = Depends(get_current_user)
):
    return current_user