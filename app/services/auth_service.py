from datetime import timedelta
from typing import Optional
from sqlmodel import Session, select
from app.db.models import User
from app.core.security import verify_password, get_password_hash, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES

class AuthService:
    def __init__(self, session: Session):
        self.session = session

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        statement = select(User).where(User.username == username)
        user = self.session.exec(statement).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def create_user(self, username: str, password: str) -> User:
        hashed_password = get_password_hash(password)
        db_user = User(username=username, hashed_password=hashed_password)
        self.session.add(db_user)
        self.session.commit()
        self.session.refresh(db_user)
        return db_user

    def create_token_for_user(self, user: User) -> dict:
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}
