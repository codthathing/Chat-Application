from app.models.chatroom_model import DualChatRoom
from app.models.user_model import User


def friends_list(user: User) -> None:
    print("\nFriends:")

    if not user.friends:
        print("You currently have no friends.")
        return

    for index, friend in enumerate(user.friends, start=1):
        print(f"{index}. {friend['username']}")


def find_friend_room(user: User, username: str) -> DualChatRoom | None:
    friend = next((item for item in user.friends if item["username"] == username), None)

    return friend["room"] if friend else None
