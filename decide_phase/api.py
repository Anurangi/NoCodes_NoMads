from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict
from decide_phase.schema import DecisionContext
from decide_phase.orchestrator import DecisionOrchestrator


class DecideRequestHandler(BaseHTTPRequestHandler):
    orchestrator = DecisionOrchestrator()

    def _send_json(self, payload: Dict[str, object], status_code: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path != "/decide":
            self.send_error(404, "Not Found")
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        try:
            raw_body = self.rfile.read(content_length)
            data = json.loads(raw_body.decode("utf-8"))
            context = DecisionContext.from_dict(data)
            result = self.orchestrator.decide(context)
            self._send_json(result.to_dict())
        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON")
        except Exception as exc:
            self.send_error(500, str(exc))

    def log_message(self, format: str, *args) -> None:
        return


def run_service(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = HTTPServer((host, port), DecideRequestHandler)
    print(f"Decide phase service listening at http://{host}:{port}/decide")
    server.serve_forever()


if __name__ == "__main__":
    run_service()
