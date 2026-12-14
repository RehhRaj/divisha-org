import argparse
import json
import ssl
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

HOST = "127.0.0.1"
PORT = 8765
PRIVATE_MARKER = "DIVISHA_SYNTHETIC_PRIVATE_MARKER"


class MockAPI(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlsplit(self.path)

        if parsed.path != "/api/page/":
            self.send_json(404, {})
            return

        hostname = parse_qs(parsed.query).get("host", [""])[0]
        scenario = hostname.split(".")[0]
        request_id = self.headers.get("X-Request-ID", "")

        print(
            f"scenario={scenario} request_id={request_id}",
            flush=True,
        )

        if scenario == "missing":
            self.send_json(404, {"detail": "Not found"})
            return

        if scenario == "failure":
            self.send_json(500, {"detail": PRIVATE_MARKER})
            return

        if scenario == "invalid-json":
            self.send_body(200, b"{invalid-json")
            return

        if scenario == "invalid-contract":
            self.send_json(200, {"title": "Incomplete"})
            return

        if scenario == "redirect":
            scheme = (
                "https"
                if isinstance(self.connection, ssl.SSLSocket)
                else "http"
            )

            self.send_response(302)
            self.send_header(
                "Location",
                f"{scheme}://{HOST}:{PORT}/unexpected/",
            )
            self.end_headers()
            return

        if scenario == "timeout":
            time.sleep(8)

        # Landing-page fixtures for runtime URL-policy verification.
        landing_links = {
            "platform-landing": "https://restau.divisha.org/",
            "business-landing": "https://demo-restau.divisha.org/",
            "local-landing": "http://restau.localhost:3000/",
            "custom-landing": "http://restau.dev.test:3000/",
            "external-http": "http://example.org/",
            "spoofed-local": "http://restau.localhost.example.org/",
        }

        if scenario in landing_links:
            landing = {
                "page_type": (
                    "business_landing"
                    if scenario == "business-landing"
                    else "platform_landing"
                ),
                "title": f"Mock Landing - {scenario}",
                "description": f"Test landing for {scenario}",
                "pricing": "Test pricing",
                "links": [
                    {
                        "label": "Test Business Link",
                        "href": landing_links[scenario],
                    }
                ],
            }

            self.send_json(200, landing)
            return

        page = {
            "title": f"Mock Website - {scenario}",
            "description": f"Test website for {scenario}",
            "site_name": f"Mock Tenant - {scenario}",
            "template": "restaurant-classic",
            "business_type": "restau",
            "hours": "9 AM - 9 PM",
            "contact": "",
            "design": "",
            "story_image_url": "",
            "favicon_url": None,
            "hero_image_url": None,
            "whatsapp_url": None,
            "offerings": [
                {
                    "name": f"Test Offering - {scenario}",
                    "detail": "Test description",
                    "image_url": "",
                }
            ],
            "presentation": None,
            "navigation": None,
        }

        if scenario == "unsafe-url":
            page["hero_image_url"] = "javascript:alert(1)"

        # Distinct values for metadata and content consistency tests.
        if scenario == "metadata":
            page["title"] = "Divisha Metadata Test Title"
            page["description"] = "Divisha Metadata Test Description"
            page["favicon_url"] = (
                "https://example.org/divisha-test-favicon.ico"
            )

        self.send_json(200, page)

    def send_json(self, status, data):
        self.send_body(
            status,
            json.dumps(data).encode("utf-8"),
        )

    def send_body(self, status, body):
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            print("Client disconnected", flush=True)

def main():
    parser = argparse.ArgumentParser(
        description="Divisha runtime mock API",
    )

    parser.add_argument("--tls-cert")
    parser.add_argument("--tls-key")

    args = parser.parse_args()

    if bool(args.tls_cert) != bool(args.tls_key):
        parser.error(
            "TLS certificate and key must be supplied together"
        )

    tls_context = None
    scheme = "http"

    if args.tls_cert and args.tls_key:
        tls_context = ssl.SSLContext(
            ssl.PROTOCOL_TLS_SERVER
        )

        tls_context.minimum_version = ssl.TLSVersion.TLSv1_2

        try:
            tls_context.load_cert_chain(
                certfile=args.tls_cert,
                keyfile=args.tls_key,
            )
        except (OSError, ssl.SSLError):
            parser.error("Unable to load TLS certificate and key")

        scheme = "https"

    with ThreadingHTTPServer((HOST, PORT), MockAPI) as server:

        if tls_context is not None:
            server.socket = tls_context.wrap_socket(
                server.socket,
                server_side=True,
            )

        print(
            f"Mock API listening on {scheme}://{HOST}:{PORT}",
            flush=True,
        )

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()