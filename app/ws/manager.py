import asyncio
import json
import os
from itertools import chain

from websockets.exceptions import ConnectionClosed
from websockets.asyncio.server import ServerConnection, serve
from asyncio.exceptions import TimeoutError
from json import JSONDecodeError
from jose import jwt, JWTError

from app.utils.get_user_rooms import get_user_rooms
from database import SessionLocal


PORT = 2378
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = os.getenv('ALGORITHM')

def load_rooms(user_id: str):
    with SessionLocal() as db:
        return get_user_rooms(user_id, db)

user_connection: dict[str, set[ServerConnection]] = {}

async def room_connection(websocket: ServerConnection):
    print("New client connected")
    rooms = []

    try:
        raw = await asyncio.wait_for(websocket.recv(), timeout=10)
        user_details = json.loads(raw)

        payload = jwt.decode(user_details["token"], str(SECRET_KEY), algorithms=[ALGORITHM])
        user_id: str = payload["id"]


        if user_details["type"] == "subscribe":
            room_details = await asyncio.to_thread(load_rooms, user_id)

            for room_id in [str(r["room_id"]) for r in chain(room_details["friends"], room_details["groups"])]:
                user_connection.setdefault(room_id, set()).add(websocket)
                rooms.append(room_id)


        try:
            async for _m in websocket:
                print(f"Request: {user_details['type']}")
        except ConnectionClosed as error:
            print(f"A client just disconnected: {error}")
    except TimeoutError:
        await websocket.close(1008, "Connection timed out")

        return
    except JSONDecodeError:
        await websocket.close(1008, "Invalid JSON error")

        return
    except KeyError:
        await websocket.close(1008, "Inavlid input key error")

        return
    except TypeError:
        await websocket.close(1008, "Inavlid input type error")

        return
    except JWTError:
        await websocket.close(1008, "Invalid token")

        return
    finally:
        for room_id in rooms:
            user_connection[room_id].discard(websocket)

            if len(user_connection[room_id]) == 0:
                del user_connection[room_id]

        rooms.clear()


async def main():
    async with serve(room_connection, "localhost", PORT) as server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        print("Starting server on port 2378")
        asyncio.run(main())
    except KeyboardInterrupt as e:
        print(f"Error: {e}")