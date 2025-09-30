from urllib.parse import parse_qs

class Request:
    def __init__(self, environ):
        self.environ = environ
        self.method = environ.get("REQUEST_METHOD", "GET").upper()
        self.path = environ.get("PATH_INFO", "/")
        self.query_string = environ.get("QUERY_STRING", "")
        self.query = {k: v[0] if len(v)==1 else v for k, v in parse_qs(self.query_string, keep_blank_values=True).items()}
        self.headers = {}
        for k, v in environ.items():
            if k.startswith("HTTP_"):
                name = k[5:].replace("_", "-").title()
                self.headers[name] = v
        if "CONTENT_TYPE" in environ:
            self.headers["Content-Type"] = environ["CONTENT_TYPE"]
        if "CONTENT_LENGTH" in environ and environ["CONTENT_LENGTH"]:
            self.headers["Content-Length"] = environ["CONTENT_LENGTH"]

        self._body = None

    def body(self):
        if self._body is None:
            try:
                length = int(self.environ.get("CONTENT_LENGTH", "0") or "0")
            except (ValueError, TypeError):
                length = 0
            self._body = self.environ.get("wsgi.input", None).read(length) if length > 0 else b""
        return self._body

    def header(self, name, default=None):
        # Headers keys stored Title-Cased
        return self.headers.get(name.title(), default)
