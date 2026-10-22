from typing import Literal
from requests import post, RequestException
from app.models.chatroom_model import DualChatRoom
from app.models.user_model import User

FriendResult = Literal["success", "already_exists", "not_found", "request_failed"]


def friend_add_condition(user: User, username: str) -> FriendResult:
    new_friend = next((item for item in User.users if item.username == username), None)

    if new_friend is None:
        return "not_found"

    if any(friend["username"] == username for friend in user.friends):
        return "already_exists"

    try:
        response = post("http://127.0.0.1:8000/friends", json={"friend_id": new_friend.id, "u_id": user.id}, timeout=10)
        response.raise_for_status()
        data = response.json()

    except (RequestException, ValueError) as error:
        print(f"\nUnable to add friend: {error}")
        return "request_failed"

    room: DualChatRoom = user.create_dual_user_room(data["room_id"], new_friend)

    user.add_friends(username, room)

    return "success"


def send_friend_message(user: User, room: DualChatRoom, message: str) -> bool:
    try:
        response = post("http://127.0.0.1:8000/messages", json={"room_id": room.room_id, "u_id": user.id, "text": message}, timeout=10)
        response.raise_for_status()
        data = response.json()

    except (RequestException, ValueError) as error:
        print(f"\nUnable to send message: {error}")
        return False

    result = room.enter_chat_to_room(user.username, data["text"], data["time_stamp"])

    if result is not None:
        print(result)

    return True
