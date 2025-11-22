from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from authlib.integrations.starlette_client import OAuth
from datetime import datetime, timedelta, timezone
import jwt
from jwt.exceptions import InvalidTokenError
from typing import Annotated

from sqlmodel import select, Session
from config import settings
from database.config import get_session
from database.models.user import User
from lib.schemas import TokenData

router = APIRouter(prefix="/auth/google", tags=["google_oauth"])

if not (settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET):
    raise RuntimeError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET must be set in env")

oauth = OAuth()
oauth.register(
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
    authorize_params={"scope": "openid email profile"},
    access_token_url="https://oauth2.googleapis.com/token",
    userinfo_endpoint="https://www.googleapis.com/oauth2/v2/userinfo",
    client_kwargs={"scope": "openid email profile"},
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration"
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    secret_key = settings.SECRET_KEY
    if not secret_key:
        raise ValueError("SECRET_KEY must be set in settings")
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=settings.ALGORITHM)
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: Annotated[Session, Depends(get_session)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        secret_key = settings.SECRET_KEY
        if not secret_key:
            raise ValueError("SECRET_KEY must be set in settings")
        payload = jwt.decode(token, secret_key, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except InvalidTokenError:
        raise credentials_exception
    stmt = select(User).where(User.email == token_data.email)
    user = session.exec(stmt).first()
    if user is None:
        raise credentials_exception
    return user

@router.get("")
async def auth_google(request: Request):
    if oauth.google is None:
        raise HTTPException(status_code=500, detail="OAuth client not initialized")
    redirect_uri = request.url_for("google_callback")
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/callback")
async def google_callback(request: Request, session: Annotated[Session, Depends(get_session)]):
    if oauth.google is None:
        raise HTTPException(status_code=500, detail="OAuth client not initialized")
    try:
        token = await oauth.google.authorize_access_token(request) # type: ignore[union-attr]
        user_info = await oauth.google.userinfo(token=token) # type: ignore[union-attr]
        google_id = user_info.get("sub")
        email = user_info.get("email")
        full_name = user_info.get("name")
        picture = user_info.get("picture")

        stmt = select(User).where(User.email == email)
        user = session.exec(stmt).first()
        if not user:
            user = User(google_id=google_id, email=email, full_name=full_name, picture=picture)
            session.add(user)
            session.commit()
            session.refresh(user)

        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
        return JSONResponse({"access_token": access_token, "token_type": "bearer", "user": jsonable_encoder(user)})
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))