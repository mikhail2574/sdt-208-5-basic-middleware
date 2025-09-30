from yourapi import YourAPI, Response, BaseMiddleware
from yourapi.request import Request
import time

app = YourAPI()

# Part 3: Middleware examples

# Logging middleware
@app.middleware("http")
def logging_middleware(request: Request, call_next):
    print(f"[LOG] -> {request.method} {request.path}")
    resp = call_next(request)
    print(f"[LOG] <- {request.method} {request.path} status={resp.status}")
    return resp

# Timing middleware
@app.middleware("http")
def timing_middleware(request: Request, call_next):
    start = time.perf_counter()
    resp = call_next(request)
    elapsed = (time.perf_counter() - start) * 1000.0
    # Add/append header
    resp.set_header("X-Process-Time", f"{elapsed:.2f}ms")
    return resp

# Authorization middleware (global, but enforces only for /secure*)
VALID_TOKEN = "Bearer secret-token"

@app.middleware("http")
def auth_middleware(request: Request, call_next):
    if request.path.startswith("/secure"):
        token = request.header("Authorization")
        if token != VALID_TOKEN:
            return Response.text("Unauthorized", 401, headers=[("WWW-Authenticate", 'Bearer realm="YourAPI", error="invalid_token"')])
    return call_next(request)

# Footer middleware: append HTML comment to text responses
@app.middleware("http")
def footer_middleware(request: Request, call_next):
    resp = call_next(request)
    ctype = resp.get_header("Content-Type", "")
    if "text/html" in ctype or "text/plain" in ctype:
        resp.body = resp.body + b"\n<!-- Served by YourAPI Footer -->"
    return resp

# Optional Part 4: class-based middleware (example class only; not registered globally here)
class PoweredByHeader(BaseMiddleware):
    def dispatch(self, request: Request, call_next):
        resp = call_next(request)
        resp.set_header("X-Powered-By", "YourAPI/0.1")
        return resp

# Routes
def home(request: Request):
    return Response.html("<h1>YourAPI demo</h1>")

def log_test(request: Request):
    return Response.text("Log test OK")

def time_test(request: Request):
    # simulate small processing
    time.sleep(0.01)
    return Response.text("Time test OK")

def secure(request: Request):
    return Response.text("Top secret! Access granted.")

def footer_test(request: Request):
    return Response.html("<p>Hello with footer</p>")

# Part 5 (optional): route-specific middleware
def route_auth_middleware(request: Request, call_next):
    token = request.header("Authorization")
    if token != "Bearer route-token":
        return Response.text("Route Unauthorized", 401)
    return call_next(request)

def secure_ping(request: Request):
    return Response.json({"ok": True, "msg": "pong-secure"})

def open_ping(request: Request):
    return Response.json({"ok": True, "msg": "pong-open"})

# Register routes
app.add_route("/", home)
app.add_route("/log-test", log_test)
app.add_route("/time-test", time_test)
app.add_route("/secure", secure)
app.add_route("/footer-test", footer_test)
app.add_route("/secure/ping", secure_ping, middlewares=[route_auth_middleware])  # route-specific auth
app.add_route("/open/ping", open_ping)

# WSGI entry point
application = app
