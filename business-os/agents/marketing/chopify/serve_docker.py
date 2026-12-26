#!/usr/bin/env python3
"""Docker wrapper for Chopify Studio binding 0.0.0.0 with configurable allowed hosts."""

import os

import dashboard

CHOPIFY_HOST = os.environ.get("CHOPIFY_HOST", "0.0.0.0")
CHOPIFY_PORT = int(os.environ.get("CHOPIFY_PORT", "8765"))
DEFAULT_ALLOWED_HOSTS = (
    "127.0.0.1:8765,127.0.0.1:18410,localhost:8765,localhost:18410,chopify:8765"
)
ALLOWED_HOSTS = {
    h.strip()
    for h in os.environ.get("CHOPIFY_ALLOWED_HOSTS", DEFAULT_ALLOWED_HOSTS).split(",")
    if h.strip()
}
ALLOWED_ORIGINS = {f"http://{h}" for h in ALLOWED_HOSTS} | {
    f"https://{h}" for h in ALLOWED_HOSTS
}


class DockerHandler(dashboard.Handler):
    """Handler allowing configured Host and Origin headers behind Docker port forwarding."""

    def valid_host(self):
        return self.headers.get("Host") in ALLOWED_HOSTS

    def do_POST(self):
        origin = self.headers.get("Origin")
        if origin is not None and origin in ALLOWED_ORIGINS:
            del self.headers["Origin"]
            self.headers["Origin"] = f"http://127.0.0.1:{self.server.server_port}"
        return super().do_POST()


def main():
    server = dashboard.ThreadingHTTPServer((CHOPIFY_HOST, CHOPIFY_PORT), DockerHandler)
    server.app = dashboard.Studio("projects")
    print(f"Chopify Studio listening on http://{CHOPIFY_HOST}:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.app.close()
        server.server_close()


if __name__ == "__main__":
    main()
