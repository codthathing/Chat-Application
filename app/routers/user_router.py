from fastapi import APIRouter, Depends, HTTPException
import models
from app.schemas.user_schema import UserOut, UserDetailsOut, UserUsername, UserEmail
from typing import List, Annotated
from app.routers.auth_router import get_current_user, db_dependency
from starlette import status

from app.utils.get_user_rooms import get_user_rooms

user_dependency = Annotated[dict, Depends(get_current_user)]
router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=List[UserOut])
def get_users(db: db_dependency):
    return db.query(models.User).all()


@router.get("/me/{user_id}", response_model=UserDetailsOut)
def get_user_details(authenticated: user_dependency, db: db_dependency):
    if authenticated is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not signed in!")

    return get_user_rooms(authenticated["user_id"], db)


@router.patch("/username/{u_id}")
def update_username(user: UserUsername, authenticated: user_dependency, db: db_dependency):
    if authenticated is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not signed in!")

    user_model = db.query(models.User).filter(models.User.id == user.u_id).first()

    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")

    user_model.username = user.username
    db.commit()

    return {"success": "Username updated"}


@router.patch("/email/{u_id}")
def update_email(user: UserEmail, authenticated: user_dependency, db: db_dependency):
    if authenticated is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Kindly sign in!")

    user_model = db.query(models.User).filter(models.User.id == user.u_id).first()

    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")

    user_model.email = user.email
    db.commit()

    return {"success": "Email updated"}