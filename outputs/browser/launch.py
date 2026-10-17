"""Start the browser game on a free loopback port. Python standard library only."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import webbrowser


class QuietHandler(SimpleHTTPRequestHandler):
    # Windows registry MIME associations must not turn modules into downloads.
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}

    def end_headers(self):
        # A source refresh must not mix modules from different checkpoints.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format, *args):
        pass


def create_server():
    handler = partial(QuietHandler, directory=str(Path(__file__).resolve().parent))
    return ThreadingHTTPServer(("127.0.0.1", 0), handler)


def main():
    server = create_server()
    url = "http://127.0.0.1:%d/" % server.server_port
    print("Opening Marbles in your browser...", flush=True)
    print(url, flush=True)
    threading.Timer(0.2, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
