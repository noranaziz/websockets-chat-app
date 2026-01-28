# bonus server using http
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, time

messages = []

class HTTPChat(BaseHTTPRequestHandler):
    def set_headers(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    
    # client polls to retrieve all messages
    def do_GET(self):
        self.set_headers()
        self.wfile.write(json.dumps(messages).encode())
    
    # client sends a message
    def do_POST(self):
        length = int(self.headers.get('content-length'))
        data = json.loads(self.rfile.read(length))
        data['serverReceived'] = time.time()
        messages.append(data)

        self.set_headers()
        self.wfile.write(json.dumps({'status': 'ok'}).encode())

print('HTTP server running on http://localhost:8080')
server = HTTPServer(('localhost', 8080), HTTPChat)

try:
    server.serve_forever() # run forever
except KeyboardInterrupt:
    print('\nHTTP server stopped.')
    server.server_close()