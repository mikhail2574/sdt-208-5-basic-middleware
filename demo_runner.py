import io, sys
from app import application

def make_environ(path="/", method="GET", headers=None, body=b""):
    headers = headers or {}
    env = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": "",
        "SERVER_NAME": "localhost",
        "SERVER_PORT": "8080",
        "wsgi.version": (1, 0),
        "wsgi.url_scheme": "http",
        "wsgi.input": io.BytesIO(body),
        "wsgi.errors": sys.stderr,
        "wsgi.multithread": False,
        "wsgi.multiprocess": False,
        "wsgi.run_once": False,
        "CONTENT_LENGTH": str(len(body)) if body else "0",
    }
    for k,v in headers.items():
        key = "HTTP_" + k.upper().replace("-", "_")
        env[key] = v
    return env

def start_response(status, headers):
    print("STATUS:", status)
    print("HEADERS:", headers)

def hit(path, headers=None):
    print(f"\n=== REQUEST {path} ===")
    body = b"".join(application(make_environ(path, headers=headers), start_response))
    print("BODY:", body.decode("utf-8", errors="ignore"))

def main():
    # Show each demo endpoint
    hit("/log-test")
    hit("/time-test")
    hit("/footer-test")
    # Unauthorized secure
    hit("/secure")
    # Authorized secure
    hit("/secure", headers={"Authorization": "Bearer secret-token"})
    # Route-specific auth
    hit("/secure/ping")  # unauthorized
    hit("/secure/ping", headers={"Authorization": "Bearer route-token"})  # authorized
    hit("/open/ping")

if __name__ == "__main__":
    main()
