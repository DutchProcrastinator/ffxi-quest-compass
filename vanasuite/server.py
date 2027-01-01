"""Gives the page to a web view that has no address scheme of its own (Windows). Only this computer can reach it,
and only by an address with a secret in it, so other programs and web pages can't read along. No GUI code."""
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# What Windows needs on top of the page, before the page's own script.
EXTRA = b'<link rel="stylesheet" href="windows.css"><script src="windows.js"></script>\n<script src="app.js">'


class Server:
    def __init__(self, resource):
        """resource(path) -> (data, content type)."""
        token, lock = secrets.token_urlsafe(24), threading.Lock()

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                _, given, path = (self.path.split("?")[0] + "//").split("/", 2)
                path = path.rstrip("/")
                if not secrets.compare_digest(given.encode(), token.encode()):
                    return self.send_error(404)
                try:
                    with lock:      # one at a time: maps are made and kept on the way
                        data, kind = resource(path)
                except (OSError, ValueError, AttributeError, KeyError):
                    return self.send_error(404)
                if path == "index.html":
                    data = data.replace(b'<script src="app.js">', EXTRA)
                self.send_response(200)
                self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.base = f"http://127.0.0.1:{self.server.server_port}/{token}/"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
