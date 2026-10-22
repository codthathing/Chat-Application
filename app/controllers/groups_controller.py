from app.models.user_model import User, GroupUser
from app.models.chatroom_model import MultiChatRoom
from app.services.groups_list_service import (groups_list, find_group_room)
from app.services.create_group_service import (create_group, add_group_member, add_group_admin, send_group_message)
from app.services.add_friend_service import friend_add_condition
from app.utils.get_room_messages import get_room_messages
from app.utils.get_room_users import get_room_users
from app.utils.display_room_infos import display_room_infos


def select_group_members(user: User) -> list[User] | None:
    members: list[User] = []

    while True:
        choice = input("\n1. Add a group member\n2. Create group\n3. Cancel\n\n")

        if choice == "2":
            return members

        if choice == "3":
            return None

        if choice != "1":
            print("\nOption not available!")
            continue

        username = input("\nEnter username: ").strip()

        if not username:
            print("\nUsername cannot be empty.")
            continue

        if username == user.username:
            print("\nYou're already the group creator.")
            continue

        if any(member.username == username for member in members):
            print("\nUser already selected.")
            continue

        target = next((item for item in User.users if item.username == username), None)

        if target is None:
            print(f"\nUser @{username} doesn't exist!")
            continue

        if not any(friend["username"] == username for friend in user.friends):
            choice = input(f"\n@{username} is not your friend.\n1. Add to friends\n2. Skip\n\n")

            if choice != "1":
                continue

            result = friend_add_condition(user, username)

            if result not in ("success", "already_exists"):
                print(f"\nUnable to add @{username} as a friend.")
                continue

        members.append(target)
        print(f"\n@{username} added to potential group members.")


def group_chat_details(user: User, room: MultiChatRoom, group_name: str) -> None:
    while True:
        print(f"\nGroup Name: {group_name}")

        get_room_messages(room)
        get_room_users(room)

        room_messages = room.messages
        room_users = room.users

        if room_messages is not None:
            display_room_infos(room_messages, sort_key=lambda m: m.created_at, formatter=lambda index, m: f"[{m.created_at}] "f"{m.username}: {m.text}", title="Messages")

        if room_users is not None:
            display_room_infos(room_users, sort_key=lambda member: member.role != "admin", formatter=lambda index, member: f"{index + 1}. {member.username}"f"{' (admin)' if member.role == 'admin' else ''}", title="Users")

        current_member: GroupUser | None = next((member for member in (room.users or []) if member.username == user.username), None)

        if current_member is None:
            print("\nYou are not a member of this group.")
            return

        is_admin = current_member.role == "admin"

        if is_admin:
            choice = input("\n1. Enter chat\n2. Add admin\n3. Add group member\n4. View group list\n5. Back\n\n")
        else:
            choice = input("\n1. Enter chat\n2. Add group member\n3. View group list\n4. Back\n\n")

        if choice == "1":
            message = input("\nNew message: ").strip()

            if not message:
                print("\nMessage cannot be empty.")
                continue

            send_group_message(user, room, message)

        elif is_admin and choice == "2":
            handle_add_admin(user, room)
        elif (is_admin and choice == "3") or (not is_admin and choice == "2"):
            handle_add_member(user, room)
        elif (is_admin and choice == "4") or (not is_admin and choice == "3"):
            return
        elif (is_admin and choice == "5") or (not is_admin and choice == "4"):
            return
        else:
            print("\nOption not available!")


def handle_add_member(user: User, room: MultiChatRoom) -> None:
    username = input("\nEnter new member username: ").strip()

    target = next((item for item in User.users if item.username == username), None)

    if target is None:
        print(f"\nUser @{username} doesn't exist!")
        return

    if not any(friend["username"] == username for friend in user.friends):
        print(f"\n@{username} must be your friend before being added.")
        return

    if any(member.username == username for member in (room.users or [])):
        print(f"\n@{username} is already in this group.")
        return

    if add_group_member(user, room, target):
        print(f"\n@{username} successfully added to the group!")


def handle_add_admin(user: User, room: MultiChatRoom) -> None:
    username = input("\nEnter group member username to promote: ").strip()

    target = next((member for member in (room.users or []) if member.username == username), None)

    if target is None:
        print(f"\n@{username} is not a member of this group.")
        return

    target_user = next((item for item in User.users if item.username == username), None)

    if target_user is None:
        print(f"\nUser @{username} doesn't exist.")
        return

    if target.role == "admin":
        print(f"\n@{username} is already an admin.")
        return

    if add_group_admin(user, room, target_user):
        print(f"\n@{username} is now a group admin!")


def groups_controller(user: User, start_action: str | None = None) -> None:
    if start_action == "create":
        handle_create_group(user)
        return

    while True:
        groups_list(user)

        if not user.groups:
            choice = input("\n1. Create group chat\n2. Back\n\n")

            if choice == "1":
                handle_create_group(user)
            elif choice == "2":
                return
            else:
                print("\nOption not available!")

            continue

        choice = input("\n1. Visit group chat\n2. Create group chat\n3. Back\n\n")

        if choice == "1":
            group_name = input("\nEnter group chat name: ").strip()
            room = find_group_room(user, group_name)

            if room is None:
                print(
                    f"\nGroup chat with {group_name} "
                    "does not exist in your list!"
                )
                continue

            group_chat_details(user, room, group_name)
        elif choice == "2":
            handle_create_group(user)
        elif choice == "3":
            return
        else:
            print("\nOption not available!")


def handle_create_group(user: User) -> None:
    group_name = input("\nEnter a group name: ").strip()

    if not group_name:
        print("\nGroup name cannot be empty.")
        return

    members = select_group_members(user)

    if members is None:
        print("\nGroup creation cancelled.")
        return

    room = create_group(user, group_name, members)

    if room is None:
        print("\nUnable to create group.")
        return

    print("\nGroup successfully created!")
    group_chat_details(user, room, group_name)
