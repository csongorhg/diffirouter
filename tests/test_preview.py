"""Exercise preview startup and HTTP delivery through its public CLI."""

from pathlib import Path
import queue
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class PreviewTests(unittest.TestCase):
    def start_preview(self, *args):
        temporary = tempfile.TemporaryDirectory(prefix="preview working directory ")
        self.addCleanup(temporary.cleanup)
        process = subprocess.Popen(
            [sys.executable, str(ROOT / "scripts/preview.py"), *args],
            cwd=temporary.name, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8",
        )
        self.addCleanup(self.stop_preview, process)
        return process

    @staticmethod
    def stop_preview(process):
        if not process.stdout.closed:
            try:
                process.communicate("\n" if process.poll() is None else None, timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()

    def ready_url(self, process):
        startup = queue.Queue()
        def read_output():
            lines = []
            for line in process.stdout:
                lines.append(line)
                if line.startswith("Press Enter or Ctrl+C"):
                    break
            startup.put(lines)
        threading.Thread(target=read_output, daemon=True).start()
        lines = startup.get(timeout=10)
        self.assertTrue(lines, "Preview exited without a readiness message")
        self.assertTrue(lines[0].startswith("Ready: http://127.0.0.1:"), lines)
        return lines[0].removeprefix("Ready: ").strip(), "".join(lines)

    def test_ready_page_assets_and_clean_stop_from_another_directory(self):
        process = self.start_preview("--port", "0")
        url, startup = self.ready_url(process)
        for name in ("index.html", "app.js", "style.css"):
            with HTTP.open(url + name, timeout=3) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.read(), (ROOT / "frontend" / name).read_bytes())
        output, _ = process.communicate("\n", timeout=5)
        self.assertEqual(process.returncode, 0, output)
        self.assertIn("browser verification is still required", startup)
        self.assertIn((ROOT / "frontend/index.html").as_uri(), startup)

    def test_only_presentation_assets_are_served(self):
        process = self.start_preview("--port", "0")
        url, _ = self.ready_url(process)
        origin = url.removesuffix("frontend/")
        for path in (".git/config", "working/private.txt", "frontend/package.json",
                     "frontend/node_modules/", "frontend/../app.js", "frontend/%2e%2e/app.js", ""):
            with self.assertRaises(urllib.error.HTTPError) as raised:
                HTTP.open(origin + path, timeout=3)
            self.assertEqual(raised.exception.code, 404, path)
            raised.exception.close()
        with HTTP.open(origin + "docs/submission/evidence.md", timeout=3) as response:
            self.assertEqual(response.status, 200)
            self.assertTrue(response.headers["Content-Type"].startswith("text/plain"))
            self.assertEqual(response.headers["Cache-Control"], "no-store")

    def test_occupied_port_reports_failure_and_file_fallback(self):
        with socket.socket() as occupied:
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                occupied.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            occupied.bind(("127.0.0.1", 0))
            occupied.listen()
            process = self.start_preview("--port", str(occupied.getsockname()[1]))
            output, _ = process.communicate(timeout=5)
        self.assertNotEqual(process.returncode, 0)
        self.assertNotIn("Ready:", output)
        self.assertIn("Preview unavailable:", output)
        self.assertIn("--port 0", output)
        self.assertIn((ROOT / "frontend/index.html").as_uri(), output)

    def test_missing_page_reports_failure_without_claiming_readiness(self):
        with tempfile.TemporaryDirectory(prefix="preview checkout ") as directory:
            script = Path(directory) / "scripts/preview.py"
            script.parent.mkdir()
            shutil.copyfile(ROOT / "scripts/preview.py", script)
            result = subprocess.run([sys.executable, str(script), "--port", "0"],
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("Ready:", result.stdout)
            self.assertIn("Preview unavailable:", result.stdout)
            self.assertIn((Path(directory).resolve() / "frontend/index.html").as_uri(), result.stdout)


if __name__ == "__main__":
    unittest.main()
