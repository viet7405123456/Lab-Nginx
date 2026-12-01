import os
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVER_NAME = os.environ.get("SERVER_NAME", socket.gethostname())
SLOW_MS = int(os.environ.get("SLOW_MS", "0"))  # dùng để giả lập server xử lý chậm khi test least_conn

request_count = 0


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global request_count
        request_count += 1

        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
            return

        if SLOW_MS > 0:
            time.sleep(SLOW_MS / 1000)

        body = f"Server: {SERVER_NAME} | Request #{request_count}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"[{SERVER_NAME}] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), Handler)
    print(f"Backend '{SERVER_NAME}' listening on :8080 (SLOW_MS={SLOW_MS})")
    server.serve_forever()
