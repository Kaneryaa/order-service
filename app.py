import json
import os
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

PATH = "/orders"
records = {}


def lookup(resource, port, identifier):
    if type(identifier) is not int or identifier <= 0:
        raise ValueError(f"invalid ID for {resource}")
    host = os.getenv(f"{resource.upper()}_HOST", "127.0.0.1")
    connection = HTTPConnection(host, port, timeout=2)
    try:
        connection.request("GET", f"/{resource}/{identifier}")
        response = connection.getresponse()
        if response.status == 404:
            raise ValueError(f"unknown ID for {resource}")
        if response.status != 200:
            raise HTTPException()
        return json.loads(response.read())
    finally:
        connection.close()


def create(data):
    user = lookup("users", 8001, data.get("user_id"))
    product = lookup("products", 8002, data.get("product_id"))
    quantity = data.get("quantity", 1)
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity must be a positive integer")
    return {"user_id": user["id"], "product_id": product["id"],
            "quantity": quantity, "total_cents": quantity * product["price_cents"]}


def handle(method, path, body):
    if path == PATH:
        if method == "GET":
            return 200, list(records.values())
        data = json.loads(body)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        item = {"id": len(records) + 1, **create(data)}
        records[str(item["id"])] = item
        return 201, item
    if method == "GET" and path.startswith(PATH + "/"):
        key = path[len(PATH) + 1:]
        if key in records:
            return 200, records[key]
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def dispatch(self):
        try:
            path = urlsplit(self.path).path.rstrip("/")
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 65536:
                raise ValueError("invalid request size")
            if path == "/health" and self.command == "GET":
                status, result = 200, {"status": "ok"}
            elif not path.startswith("/"):
                status, result = 404, {"error": "unknown route"}
            else:
                status, result = handle(self.command, path, self.rfile.read(size))
        except (UnicodeError, json.JSONDecodeError, RecursionError):
            status, result = 400, {"error": "invalid JSON"}
        except ValueError as error:
            status, result = 400, {"error": str(error)}
        except (OSError, HTTPException):
            status, result = 502, {"error": "service unavailable"}
        payload = json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    do_GET = do_POST = dispatch


if __name__ == "__main__":
    with HTTPServer((os.getenv("BIND_HOST", "127.0.0.1"), 8003), Handler) as server:
        server.serve_forever()
