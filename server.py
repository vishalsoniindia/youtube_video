#!/usr/bin/env python3
"""
Local test server for the location-capture page.

Run:  python3 server.py
Then open the URL it prints (http://localhost:8000/) on this machine,
or on your phone via your computer's LAN IP (also printed).

What it does:
  GET  /           -> serves index.html, with ENDPOINT + REDIRECT_URL rewritten
                      to point at this local server (so you can test end-to-end
                      without deploying Apps Script or editing index.html).
  POST /collect    -> stands in for the Apps Script doPost. Parses the JSON,
                      prints it, and appends it to collected.jsonl. Returns "ok".
  GET  /confirm    -> a stand-in "your own URL" destination page to prove the
                      redirect works. Swap REDIRECT_URL for your real URL in
                      production.

localhost is a secure context, so navigator.geolocation works here without HTTPS.
This server touches only the files in its own folder and is for local testing.
"""

import http.server
import json
import os
import socket
import datetime

PORT = 8000
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "collected.jsonl")

CONFIRM_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Confirmed</title>
<style>
  body{font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#0f1115;
       color:#e8eaed;display:flex;align-items:center;justify-content:center;
       min-height:100vh;margin:0;text-align:center;padding:24px}
  .box{max-width:360px}
  h1{font-size:1.4rem;margin:0 0 8px}
  p{color:#9aa0ac}
</style></head>
<body><div class="box">
  <h1>✅ Order confirmed</h1>
  <p>This is a local stand-in for <code>REDIRECT_URL</code>.<br>
  In production, set it to your own app or confirmation page.</p>
</div></body></html>"""


def local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            path = os.path.join(HERE, "index.html")
            try:
                with open(path, "r", encoding="utf-8") as f:
                    html = f.read()
            except FileNotFoundError:
                self._send(404, "index.html not found next to server.py")
                return
            # Point the page's constants at this local server for testing.
            html = html.replace(
                'const ENDPOINT = "PASTE_YOUR_APPS_SCRIPT_EXEC_URL_HERE";',
                'const ENDPOINT = "/collect";',
            )
            html = html.replace(
                'const REDIRECT_URL = "";',
                'const REDIRECT_URL = "/confirm";',
            )
            self._send(200, html)
        elif self.path == "/confirm":
            self._send(200, CONFIRM_PAGE)
        else:
            self._send(404, "Not found")

    def do_POST(self):
        if self.path != "/collect":
            self._send(404, "Not found")
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = {"_unparsed": raw}
        data["_received_at"] = datetime.datetime.now().isoformat(timespec="seconds")

        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(data) + "\n")

        print("\n--- location received ---")
        for k in ("time", "lat", "lng", "accuracy", "mapsLink", "userAgent"):
            if k in data:
                print(f"  {k}: {data[k]}")
        print(f"  (logged to {LOG})")

        self._send(200, "ok", content_type="text/plain; charset=utf-8")

    def log_message(self, fmt, *args):
        # Quieter default logging; we print our own lines on POST.
        return


def main():
    os.chdir(HERE)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    ip = local_ip()
    print("Location-capture test server running.")
    print(f"  On this computer : http://localhost:{PORT}/")
    print(f"  On your phone    : http://{ip}:{PORT}/   (same Wi-Fi network)")
    print(f"  POST endpoint    : /collect   ->  {LOG}")
    print(f"  Redirect target  : /confirm")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
