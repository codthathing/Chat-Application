from requests import post, patch, RequestException
from app.models.chatroom_model import MultiChatRoom
from app.models.user_model import User


BASE_URL = "http://127.0.0.1:8000"


def create_group(user: User, group_name: str, group_users: list[User]) -> MultiChatRoom | None:
    try:
        response = post(f"{BASE_URL}/groups", json={ "group_name": group_name, "u_id": user.id}, timeout=10)
        response.raise_for_status()
        data = response.json()

    except (RequestException, ValueError) as error:
        print(f"\nUnable to create group: {error}")
        return None

    group_id = data["group"]["id"]
    successful_members: list[User] = []

    for member in group_users:
        try:
            member_response = post(f"{BASE_URL}/group-members", json={"u_id": member.id, "group_id": group_id}, timeout=10)
            member_response.raise_for_status()
            successful_members.append(member)

        except RequestException as error:
            print(f"\nUnable to add @{member.username} to group: {error}")

    room = user.create_multi_user_room(group_id, group_name, successful_members)

    user.add_group(group_name, room)

    return room


def add_group_member(user: User, room: MultiChatRoom, target_user: User) -> bool:
    try:
        response = post(f"{BASE_URL}/group-members", json={ "u_id": target_user.id, "group_id": room.room_id}, timeout=10)
        response.raise_for_status()

    except RequestException as error:
        print(f"\nUnable to add group member: {error}")
        return False

    result = room.add_user_to_room(user, target_user)

    if result != "success":
        print(result)
        return False

    return True


def add_group_admin(user: User, room: MultiChatRoom, target_user: User) -> bool:
    try:
        response = patch(f"{BASE_URL}/group-members/{room.room_id}/{target_user.id}", json={ "u_id": target_user.id, "group_id": room.room_id, "role": "admin"}, timeout=10)
        response.raise_for_status()

    except RequestException as error:
        print(f"\nUnable to promote group admin: {error}")
        return False

    result = room.add_room_admin(user, target_user)

    if result != "success":
        print(result)
        return False

    return True


def send_group_message(user: User, room: MultiChatRoom, message: str) -> bool:
    try:
        response = post(f"{BASE_URL}/messages", json={ "room_id": room.room_id, "u_id": user.id, "text": message}, timeout=10)
        response.raise_for_status()
        data = response.json()

    except (RequestException, ValueError) as error:
        print(f"\nUnable to send group message: {error}")
        return False

    result = room.enter_chat_to_room(user.username, data["text"], data["time_stamp"])

    if result is not None:
        print(result)

    return True