import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_token, read_token
from app.models.user import User
from app.schemas.auth import RegisterRequest, TokenResponse, UserResponse
from app.services import users

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
bearer = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def unauthorized(message: str) -> HTTPException:
    return HTTPException(401, message, headers={"WWW-Authenticate": "Bearer"})


def current_user(token: str = Depends(bearer), db: Session = Depends(get_db)) -> User:
    """Add this to any route that needs a logged-in user."""
    try:
        user = db.get(User, read_token(token))
    except (jwt.InvalidTokenError, ValueError):
        user = None
    if user is None:
        raise unauthorized("Invalid or expired token")
    return user


@router.post("/register", response_model=UserResponse, status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    user = users.create_user(db, body.email, body.password)
    if user is None:
        raise HTTPException(409, "Email already registered")
    return user


@router.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = users.authenticate(db, form.username, form.password)  # username = email
    if user is None:
        raise unauthorized("Wrong email or password")
    return TokenResponse(access_token=create_token(user.id))


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(current_user)):
    return user
