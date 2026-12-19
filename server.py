"""Serve the EcoTwin dashboard and connect its AI advisor to C++ and local Ollama."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent


def executable():
    for relative in ("build/ecotwin", "build/ecotwin.exe", "build/Debug/ecotwin.exe",
                     "build/Release/ecotwin.exe", "ecotwin", "ecotwin.exe"):
        path = ROOT / relative
        if path.is_file():
            return path
    return None


def city_input(data):
    name = data.get("name")
    population = data.get("population")
    budget = data.get("budget")
    pollution = data.get("pollution")
    if not isinstance(name, str) or not name.strip() or len(name) > 80 or any(ord(c) < 32 for c in name):
        raise ValueError("Invalid city name")
    if type(population) is not int or not 1 <= population <= 10000000:
        raise ValueError("Invalid population")
    if type(budget) not in (int, float) or not math.isfinite(budget) or not 0 <= budget <= 100000000:
        raise ValueError("Invalid budget")
    if type(pollution) is not int or not 0 <= pollution <= 100:
        raise ValueError("Invalid pollution score")
    return f"{name.strip()}\n{population}\n{budget}\n{pollution}\n"


def generate(data):
    city = city_input(data)
    exe = executable()
    if not exe:
        raise ValueError("Build the C++ simulator first")
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([str(exe)], input=city.encode("utf-8"), cwd=folder,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True, timeout=15)
        prompt = (Path(folder) / "city_prompt.txt").read_text(encoding="utf-8")
    payload = json.dumps({"model": os.environ.get("ECOTWIN_MODEL", "llama3.2"),
                          "prompt": prompt, "stream": False}).encode("utf-8")
    request = urllib.request.Request("http://localhost:11434/api/generate", data=payload,
                                     headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=300) as response:
        result = json.load(response)
    answer = result.get("response", "").strip()
    if not answer:
        raise ValueError("The model returned no text")
    return answer


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            self.send_json(200, {"ready": executable() is not None})
        elif self.path in ("/", "/dashboard.html"):
            body = (ROOT / "dashboard.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/ai":
            self.send_json(404, {"error": "Not found"})
            return
        origin = self.headers.get("Origin")
        if origin and origin not in ("http://localhost:8765", "http://127.0.0.1:8765"):
            self.send_json(403, {"error": "Origin rejected"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Invalid request")
            self.send_json(200, {"text": generate(data)})
        except (ValueError, OSError, subprocess.SubprocessError, urllib.error.URLError) as exc:
            self.send_json(400, {"error": str(exc)})


if __name__ == "__main__":
    print("EcoTwin dashboard: http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
