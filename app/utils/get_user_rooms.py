from typing import cast

from app.utils.get_user_by_id import get_user_by_id
from uuid import UUID

import models
from app.routers.auth_router import db_dependency


def get_user_rooms(user_id: str, db: db_dependency):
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