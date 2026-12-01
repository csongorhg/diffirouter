"""Serve the offline presentation on loopback after verifying HTTP readiness."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from urllib.parse import urlsplit
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
ASSETS = {
    "/frontend/": (FRONTEND / "index.html", "text/html; charset=utf-8"),
    "/frontend/index.html": (FRONTEND / "index.html", "text/html; charset=utf-8"),
    "/frontend/app.js": (FRONTEND / "app.js", "text/javascript; charset=utf-8"),
    "/frontend/style.css": (FRONTEND / "style.css", "text/css; charset=utf-8"),
    "/docs/submission/evidence.md": (ROOT / "docs/submission/evidence.md", "text/plain; charset=utf-8"),
    **{f"/frontend/visuals/{name}.png": (FRONTEND / "visuals" / f"{name}.png", "image/png")
       for name in ("ticket", "plan", "results")},
}


class PreviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        asset = ASSETS.get(urlsplit(self.path).path)
        if asset is None:
            self.send_error(404)
            return
        path, content_type = asset
        try:
            # A replaced/symlinked artifact must still resolve inside this checkout.
            if not path.resolve().is_relative_to(ROOT):
                self.send_error(404)
                return
            data = path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        # Keep startup output stable; HTTP failures remain visible to the client.
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="loopback port (0 selects a free port)")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    fallback = (FRONTEND / "index.html").as_uri()
    server = None
    thread = None
    try:
        expected = {name: (FRONTEND / name).read_bytes()
                    for name in ("index.html", "app.js", "style.css")}
        server = ThreadingHTTPServer(("127.0.0.1", args.port), PreviewHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/frontend/"
        http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for name, data in expected.items():
            with http.open(url + name, timeout=3) as response:
                if response.status != 200 or response.read() != data:
                    raise OSError(f"Readiness check failed for {name}")
        print(f"Ready: {url}", flush=True)
        print("Page, JavaScript and CSS fetched successfully; browser verification is still required.", flush=True)
        print(f"Direct-file fallback: {fallback}", flush=True)
        print("Press Enter or Ctrl+C to stop.", flush=True)
        try:
            input()
        except (EOFError, KeyboardInterrupt):
            pass
        return 0
    except (OSError, ValueError) as error:
        print(f"Preview unavailable: {error}", flush=True)
        print("If the port is occupied, retry with --port 0.", flush=True)
        print(f"Direct-file fallback: {fallback}", flush=True)
        return 1
    finally:
        if server is not None:
            if thread is not None:
                server.shutdown()
                thread.join(timeout=5)
            server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
