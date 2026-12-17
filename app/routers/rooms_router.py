import asyncio
import json

from websockets.asyncio.client import connect


async def send_message(ws):
    msg = await asyncio.to_thread(input, "Enter new message: ")
    if msg.strip():
        await ws.send(msg)


async def receive_message(ws):
    while True:
        message = await ws.recv()
        print(message)


async def connect_websocket(token: str):
    async with connect("ws://127.0.0.1:2378") as ws:
        await ws.send(json.dumps({"type": "subscribe", "token": token}))

        await asyncio.sleep(30)
        # await asyncio.gather(send_message(ws), receive_message(ws))