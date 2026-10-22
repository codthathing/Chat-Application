from app.models.chatroom_model import DualChatRoom
from app.utils.display_room_infos import display_room_infos


def display_mutual_messages(room: DualChatRoom) -> None:
    room_messages = room.messages

    if room_messages is None:
        return

    if room_messages:
        print()

    display_room_infos(room_messages, sort_key=lambda message: message.created_at, formatter=lambda index, message: f"[{message.created_at}] " f"{message.username}: {message.text}")
