from app.models.chatroom_model import MultiChatRoom
from app.models.user_model import User


def groups_list(user: User) -> None:
    if not user.groups:
        print("\nYou're currently not in a group.")
        return

    print("\nGroups:")

    for index, group in enumerate(user.groups, start=1):
        print(f"{index}. {group['group_name']}")


def find_group_room(user: User, group_name: str) -> MultiChatRoom | None:
    group = next((item for item in user.groups if item["group_name"] == group_name), None)

    return group["room"] if group else None
