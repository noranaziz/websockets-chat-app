# base server using websockets
import asyncio
import websockets

# set of connected clients
clients = set()

async def handler(ws):
    clients.add(ws)
    try:
        async for message in ws:
            # echo back to same client (for latency test)
            # await ws.send(message)
            # broadcast to all other clients
            for client in clients:
                if client != ws:
                    await client.send(message)
    except websockets.exceptions.ConnectionClosedOK:
        pass
    except websockets.exceptions.ConnectionClosedError:
        pass
    finally:
        clients.remove(ws)

async def main():
    print('WebSocket server running on ws://localhost:8765')
    async with websockets.serve(handler, 'localhost', 8765):
        try:
            await asyncio.Future()  # run forever
        except asyncio.CancelledError:
            pass

try:
    asyncio.run(main())
except KeyboardInterrupt:
    print('\nWebsocket server stopped.')