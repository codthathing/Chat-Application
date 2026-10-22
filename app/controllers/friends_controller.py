from app.models.user_model import User
from app.models.chatroom_model import DualChatRoom
from app.services.friends_list_service import (friends_list, find_friend_room)
from app.services.add_friend_service import (friend_add_condition, send_friend_message)
from app.utils.get_room_messages import get_room_messages
from app.utils.display_mutual_messages import display_mutual_messages


def handle_add_friend(user: User) -> None:
    username = input("\nEnter friend username: ").strip()

    if not username:
        print("\nUsername cannot be empty.")
        return

    result = friend_add_condition(user, username)

    match result:
        case "success":
            print("\nNew friend successfully added!")
        case "already_exists":
            print("\nUser already part of friend list!")
        case "not_found":
            print(f"\nUser @{username} doesn't exist!")
        case "request_failed":
            print("\nUnable to add friend. Please try again.")


def handle_friend_chat(user: User) -> None:
    username = input("\nEnter friend username: ").strip()
    room: DualChatRoom | None = find_friend_room(user, username)

    if room is None:
        print(f"\nUser @{username} is not part of your friends list!")
        return

    while True:
        get_room_messages(room)
        display_mutual_messages(room)

        choice = input("\n1. Enter new chat\n2. View friend list\n3. Back\n\n")

        if choice == "1":
            message = input("\nNew message: ").strip()

            if not message:
                print("\nMessage cannot be empty.")
                continue

            send_friend_message(user, room, message)

        elif choice == "2":
            return

        elif choice == "3":
            return

        else:
            print("\nOption not available!")


def friends_controller(user: User, start_action: str | None = None) -> None:
    if start_action == "add":
        handle_add_friend(user)
        return

    while True:
        friends_list(user)

        if not user.friends:
            choice = input("\n1. Add a friend\n2. Back\n\n")
            if choice == "1":
                handle_add_friend(user)
            elif choice == "2":
                return
            else:
                print("\nOption not available!")

            continue

        choice = input("\n1. Visit friend chat\n2. Add a friend\n3. Back\n\n")

        if choice == "1":
            handle_friend_chat(user)
        elif choice == "2":
            handle_add_friend(user)
        elif choice == "3":
            return
        else:
            print("\nOption not available!")
