from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
import models
from app.schemas.user_schema import UserOut, UserDetailsOut, UserUsername, UserEmail
from typing import cast, List, Annotated
from app.utils.get_user_by_id import get_user_by_id
from app.routers.auth_router import get_current_user, db_dependency
from starlette import status

user_dependency = Annotated[dict, Depends(get_current_user)]
router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=List[UserOut])
def get_users(db: db_dependency):
    return db.query(models.User).all()


@router.get("/me/{user_id}", response_model=UserDetailsOut)
def get_user_details(user_id: UUID, authenticated: user_dependency, db: db_dependency):
    if authenticated is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not signed in!")

    friends = db.query(models.Friend).filter(models.Friend.u_id == user_id).all()
    groups = db.query(models.GroupMember).filter(models.GroupMember.u_id == user_id).all()

    friends_details = []
    for f in friends:
        friend = get_user_by_id(cast(UUID, cast(object, f.friend_id)), db)

        if friend:
            friends_details.append({"room_id": f.room_id, "id": friend.id, "username": friend.username})

    groups_details = []
    for g in groups:
        group = db.query(models.Group).filter(models.Group.id == g.group_id).first()

        if group:
            groups_details.append({"room_id": group.id, "group_name": group.group_name})

    return {"friends": friends_details, "groups": groups_details}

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
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not signed in!")

    user_model = db.query(models.User).filter(models.User.id == user.u_id).first()

    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")

    user_model.email = user.email
    db.commit()

    return {"success": "Email updated"}