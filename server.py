#!/usr/bin/env python3
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from app import export_cutlist, load_catalog, load_order

ROOT = Path(__file__).parent.resolve()


class ERPHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if self.path != "/api/generate":
            self.send_error(404, "Not found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        try:
            payload = json.loads(body.decode("utf-8"))
            kerf = float(payload.get("kerf", 3.2))
            catalog = payload["catalog"]
            order = payload["order"]

            tmp_catalog = ROOT / "output" / "_tmp_catalog.json"
            tmp_order = ROOT / "output" / "_tmp_order.json"
            tmp_out = ROOT / "output" / "cutlist.csv"
            tmp_catalog.parent.mkdir(parents=True, exist_ok=True)
            tmp_catalog.write_text(json.dumps(catalog, ensure_ascii=False), encoding="utf-8")
            tmp_order.write_text(json.dumps(order, ensure_ascii=False), encoding="utf-8")

            export_cutlist(load_catalog(tmp_catalog), load_order(tmp_order), kerf, tmp_out)
            csv_text = tmp_out.read_text(encoding="utf-8")
            lines = [line for line in csv_text.splitlines() if line.strip()]
            headers = lines[0].split(",") if lines else []
            rows = [dict(zip(headers, ln.split(","))) for ln in lines[1:]]

            response = json.dumps({"ok": True, "rows": rows, "csv": csv_text}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)
        except Exception as exc:
            response = json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = ThreadingHTTPServer(("0.0.0.0", port), ERPHandler)
    print(f"Mini ERP server: http://localhost:{port}/web/")
    server.serve_forever()


if __name__ == "__main__":
    main()
