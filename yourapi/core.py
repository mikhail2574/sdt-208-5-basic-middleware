from typing import Callable, List, Optional, Iterable, Tuple, Any
from .request import Request
import traceback
import sys

StatusHeadersBody = Tuple[str, list, Iterable[bytes]]

_REASON_PHRASES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    301: "Moved Permanently",
    302: "Found",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error",
}

class Response:
    def __init__(self, body: bytes = b"", status: int = 200, headers: Optional[List[Tuple[str,str]]] = None):
        self.body = body if isinstance(body, (bytes, bytearray)) else str(body).encode("utf-8")
        self.status = status
        self.headers = headers[:] if headers else []
        # Ensure Content-Length
        self.set_header("Content-Length", str(len(self.body)))
        if not any(h[0].lower() == "content-type" for h in self.headers):
            self.set_header("Content-Type", "text/plain; charset=utf-8")

    @classmethod
    def text(cls, text: str, status: int = 200, headers: Optional[List[Tuple[str,str]]] = None):
        headers = (headers or []) + [("Content-Type", "text/plain; charset=utf-8")]
        return cls(text, status, headers)

    @classmethod
    def html(cls, html: str, status: int = 200, headers: Optional[List[Tuple[str,str]]] = None):
        headers = (headers or []) + [("Content-Type", "text/html; charset=utf-8")]
        return cls(html, status, headers)

    @classmethod
    def json(cls, data: Any, status: int = 200, headers: Optional[List[Tuple[str,str]]] = None):
        import json as _json
        headers = (headers or []) + [("Content-Type", "application/json; charset=utf-8")]
        return cls(_json.dumps(data, ensure_ascii=False), status, headers)

    def to_wsgi(self) -> StatusHeadersBody:
        status = f"{self.status} {_REASON_PHRASES.get(self.status, '')}".strip()
        # Ensure Content-Length reflects final body
        self.set_header("Content-Length", str(len(self.body)))
        return status, self.headers, [self.body]

    def set_header(self, name: str, value: str):
        # Replace existing header
        replaced = False
        for i, (k, v) in enumerate(self.headers):
            if k.lower() == name.lower():
                self.headers[i] = (k, value)
                replaced = True
                break
        if not replaced:
            self.headers.append((name, value))

    def get_header(self, name: str, default=None):
        for k,v in self.headers:
            if k.lower() == name.lower():
                return v
        return default

class Route:
    def __init__(self, path: str, methods: List[str], handler: Callable[[Request], Response], middlewares: Optional[List[Callable]] = None):
        self.path = path
        self.methods = [m.upper() for m in (methods or ["GET"])]
        self.handler = handler
        self.middlewares = middlewares or []

class YourAPI:
    def __init__(self):
        self.routes: List[Route] = []
        self.middlewares: List[Callable] = []  # global

    # Part 1: middleware registration
    def add_middleware(self, middleware: Callable):
        self.middlewares.append(middleware)

    def middleware(self, type_: str):  # decorator factory, type_ ignored for simplicity
        def decorator(func: Callable):
            self.add_middleware(func)
            return func
        return decorator

    # Part 5 (optional): route-specific middleware support
    def add_route(self, path: str, handler: Callable[[Request], Response], methods: Optional[List[str]] = None, middlewares: Optional[List[Callable]] = None):
        self.routes.append(Route(path, methods or ["GET"], handler, middlewares=middlewares))

    def _find_route(self, path: str) -> Optional[Route]:
        for r in self.routes:
            if r.path == path:
                return r
        return None

    def _apply_middlewares(self, handler: Callable[[Request], Response], globals: List[Callable], locals_: List[Callable]) -> Callable[[Request], Response]:
        # Apply global first (reverse order), then route-specific (reverse order on top)
        wrapped = handler

        # Normalize handler to always return Response
        def normalized(req: Request):
            res = wrapped(req)
            if isinstance(res, Response):
                return res
            elif isinstance(res, tuple) and len(res) == 3:
                status, headers, body = res
                return Response(body, status, headers)  # not typical, but supported
            elif isinstance(res, str):
                return Response.text(res)
            else:
                return Response.text(str(res))
        wrapped = normalized

        # Build base chain with global middlewares
        for mw in reversed(globals or []):
            next_handler = wrapped
            def make_layer(mw_func, next_h):
                def layer(req: Request):
                    return mw_func(req, next_h)
                return layer
            wrapped = make_layer(mw, next_handler)

        # Route-specific on top
        for mw in reversed(locals_ or []):
            next_handler = wrapped
            def make_layer(mw_func, next_h):
                def layer(req: Request):
                    return mw_func(req, next_h)
                return layer
            wrapped = make_layer(mw, next_handler)

        return wrapped

    def __call__(self, environ, start_response):
        request = Request(environ)
        route = self._find_route(request.path)
        if route is None:
            resp = Response.text("Not Found", 404)
        elif request.method not in route.methods:
            resp = Response.text("Method Not Allowed", 405)
        else:
            try:
                handler = self._apply_middlewares(route.handler, self.middlewares, route.middlewares)
                resp = handler(request)
                if not isinstance(resp, Response):
                    resp = Response.text(str(resp))
            except Exception as e:
                print("Internal Server Error:", e, file=sys.stderr)
                traceback.print_exc()
                resp = Response.text("Internal Server Error", 500)

        status, headers, body_iter = resp.to_wsgi()
        start_response(status, headers)
        return body_iter
