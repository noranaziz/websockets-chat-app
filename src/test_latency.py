# compare latencies of websockets and HTTP
import asyncio
import websockets
import time
import requests
import csv

WS_URL = 'ws://localhost:8765'
HTTP_POST = 'http://localhost:8080'
HTTP_GET = 'http://localhost:8080/history'

# test parameters
MESSAGE_SIZES = [10, 100, 1000, 10000] # number of characters in message
HISTORY_SIZES = [10, 100, 1000, 10000] # number of messages in history
CSV_FILE = 'latency_results.csv'

# websocket test
async def test_websocket(message, history_size = None):
    print('Testing WebSocket Latency...')
    ws = await websockets.connect(WS_URL)
    start = time.time()
    payload = {
        'message': message,
        'history_size': history_size
    }
    await ws.send(str(payload))
    await ws.recv()
    end = time.time()
    await ws.close()
    return end - start

# http test
def test_http(message, history_size = None):
    print('Testing HTTP Latency...')
    start = time.time()
    requests.post(HTTP_POST, json = {
        'message': message,
        'history_size': history_size
    })
    requests.get(f'{HTTP_GET}?size={history_size}')
    end = time.time()
    return end - start

# message size scaling
async def message_size_scaling():
    print('\nTesting Message Size Scaling...')
    results = []
    for size in MESSAGE_SIZES:
        message = 'A' * size
        ws_latency = await test_websocket(message)
        http_latency = test_http(message)
        print(f'Size {size}: WS = {ws_latency} sec, HTTP = {http_latency} sec')
        results.append(['message_size', size, http_latency, ws_latency])
    return results

# chat history scaling
async def chat_history_scaling():
    print("\nTesting Chat History Scaling...")
    results = []
    for history_size in HISTORY_SIZES:
        # simulate chat history
        test_message = 'hello'
        ws_latency = await test_websocket(test_message, history_size)
        http_latency = test_http(test_message, history_size)
        print(f'History {history_size}: WS = {ws_latency} sec, HTTP = {http_latency} sec')
        results.append(['chat_history', history_size, http_latency, ws_latency])
    return results

# run tests and save csv file
async def main():
    # run tests
    all_results = []
    all_results += await message_size_scaling()
    all_results += await chat_history_scaling()

    # save to csv
    with open(CSV_FILE, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['Test', 'Size/History', 'HTTP_Latency', 'WS_Latency'])
        writer.writerows(all_results)
        print(f'Results saved to {CSV_FILE}')

asyncio.run(main())