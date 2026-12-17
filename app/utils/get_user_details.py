import asyncio
from typing import TypedDict, Any

from app.models.user_model import User
from app.models.chatroom_model import DualChatRoom, MultiChatRoom
from requests import get, post

from routers.rooms_router import connect_websocket


class AuthenticatedType(TypedDict):
    user: User | None
    access_token: str
    token_type: str


def create_user_options(choice, user_data: Any) -> AuthenticatedType:
    match choice:
        case 1:
            return authenticate_user(User(user_data["id"], user_data["username"], user_data["email"]))
        case 2:
            exit("\nThanks for using Freechat!")
        case _:
            choice = int(input(f"\n{choice} not part of options available!\n\n1. Login\n2.Exit\n\n"))

            return create_user_options(choice, user_data)


def create_user() -> AuthenticatedType:
    username: str = input("\nUsername (a-Z, 0-9, _): ")
    email: str = input("Email: ")
    password: str = input("Password: ")

    try:
        User.validate(username, email)

        res = post("http://127.0.0.1:8000/auth", json={"username": username, "email": email, "password": password})

        if not res.ok:
            print(f"\nError: {res.status_code} {res.text}")

            choice = input(f"\nTry Again? (Y/N) ")
            return create_user() if choice.lower() == "y" else exit("\nThanks for using Freechat!")

        user_data = res.json()

        choice = int(input("\nAccount successfully created!\n\n1. Login\n2. Exit\n\n"))

        return create_user_options(choice, user_data)
    except ValueError as e:
        print(str(e))

        choice = input(f"\nTry Again? (Y/N) ")
        return create_user() if choice.lower() == "y" else exit("\nThanks for using Freechat!")


def authenticate_user(user_object: User | None = None) -> AuthenticatedType:
    username = input(f"\nEnter your username: ")
    password = input(f"Enter your Password: ")

    user_response = post("http://127.0.0.1:8000/auth/token", data={"username": username, "password": password}, timeout=10)
    user_data = user_response.json()

    if not user_response.ok:
        choice = input(f"\n{user_data['detail']}")

        return verify_option_found(choice)

    user = user_object or next((u for u in User.users if u.username == username), None)

    access_token = user_data["access_token"]
    token_type = user_data["token_type"]

    if user:
        response = get(f"http://127.0.0.1:8000/users/me/{user.id}", headers={"Authorization": f"{token_type} {access_token}"}, timeout=10)

        if not response.ok:
            exit(f"\nError: {response.status_code} {response.text}")

        user_details = response.json()

        friends = user_details["friends"]
        groups = user_details["groups"]

        asyncio.run(connect_websocket(access_token))

        if friends:
            for f in friends:
                new_friend: User | None = next((u for u in User.users if u.id == f["id"]), None)

                if new_friend:
                    mutual_room: DualChatRoom = user.create_dual_user_room(f["room_id"], new_friend)
                    user.add_friends(f["username"], mutual_room)

        if groups:
            for g in groups:
                multi_room = MultiChatRoom(g["room_id"], g["group_name"])

                user.add_group(g["group_name"], multi_room)

    return {"user": user, "access_token": access_token, "token_type": token_type}


def verify_option_not_found(choice) -> AuthenticatedType | None:
    match choice:
        case 1:
            return create_user()
        case 2:
            exit("\nThanks for using Freechat!")
        case _:
            choice = input(f"\n{choice.upper()} not an option! Do you want to create an account? (Y/N) ")

            return verify_option_not_found(choice)


def verify_option_found(choice) -> AuthenticatedType:
    match choice.lower():
        case "y":
            return authenticate_user()
        case "n":
            exit("\nThanks for using Freechat!")
        case _:
            choice = input(f"\n{choice.upper()} not an option! Do you want to try again? (Y/N) ")

            return verify_option_found(choice)


def get_user_details_options(choice) -> AuthenticatedType | None:
    match choice.lower():
        case "y":
            return authenticate_user()
        case "n":
            choice = int(input(f"\n1. Create an account\n2. Exit\n\n"))

            return verify_option_not_found(choice)
        case _:
            choice = input(f"\n{choice} not part of options available, have an account (Y/N)? ")
            return get_user_details_options(choice)

def get_user_details() -> AuthenticatedType | None:
    choice = input("Have an account (Y/N)? ")

    return get_user_details_options(choice)