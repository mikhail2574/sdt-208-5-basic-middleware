from wsgiref.simple_server import make_server
from app import application

if __name__ == "__main__":
    port = 8080
    with make_server("127.0.0.1", port, application) as httpd:
        print(f"Serving on http://127.0.0.1:{port}")
        print("Routes: /, /log-test, /time-test, /secure, /footer-test, /secure/ping, /open/ping")
        print("Try: curl -i http://127.0.0.1:8080/secure -H 'Authorization: Bearer secret-token'")
        httpd.serve_forever()
