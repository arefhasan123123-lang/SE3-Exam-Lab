"""خادم محلي للموقع:  python tools/serve.py [المنفذ]"""

import functools
import http.server
import sys
import threading
import webbrowser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"


class Server(http.server.ThreadingHTTPServer):
    # على ويندوز يسمح هذا الخيار لبرنامجين بحجز المنفذ نفسه بصمت، فنعطّله لنكتشف التعارض
    allow_reuse_address = sys.platform != "win32"
    daemon_threads = True


class Handler(http.server.SimpleHTTPRequestHandler):
    # بعض أجهزة ويندوز تسجّل .js كنص عادي فيرفض المتصفح تشغيله كـ module
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".json": "application/json", ".py": "text/plain", ".wasm": "application/wasm", ".svg": "image/svg+xml"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *_):
        pass


def main():
    args = [a for a in sys.argv[1:] if a.isdigit()]
    port = int(args[0]) if args else 8080
    handler = functools.partial(Handler, directory=str(SITE))
    for candidate in range(port, port + 10):
        try:
            server, port = Server(("127.0.0.1", candidate), handler), candidate
            break
        except OSError:
            print(f"Port {candidate} is busy, trying the next one")
    else:
        raise SystemExit("No free port found")
    url = f"http://localhost:{port}/"
    print(f"SE3 Exam Lab: {url}   (Ctrl+C to stop)")
    if "--open" in sys.argv:
        threading.Timer(0.6, webbrowser.open, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
