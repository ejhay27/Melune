"""Exercise real HTTP and on-disk SQLite with synthetic credentials only."""
from contextlib import contextmanager
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, Request

USERNAME = "smoke.test"
PASSWORD = "synthetic-only: four purple umbrellas."
HERE = Path(__file__).resolve().parent


@contextmanager
def local_server(env, port):
    with subprocess.Popen(
        [sys.executable, "manage.py", "runserver", f"127.0.0.1:{port}", "--noreload"],
        cwd=HERE, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ) as server:
        try:
            for _ in range(100):
                if server.poll() is not None:
                    raise RuntimeError("Development server exited before startup")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                raise RuntimeError("Development server did not start")
            yield
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


class Browser:
    def __init__(self, port):
        self.url = f"http://127.0.0.1:{port}"
        self.jar = CookieJar()
        self.opener = build_opener(HTTPCookieProcessor(self.jar))

    def request(self, path, fields=None):
        url = self.url + path
        if fields is None:
            request = Request(url)
        else:
            self.request("/v1/csrf")
            csrf = next(c.value for c in self.jar if c.name == "melune_dev_csrf")
            request = Request(url, data=urlencode(fields).encode(), headers={
                "X-CSRFToken": csrf,
                "Content-Type": "application/x-www-form-urlencoded",
            })
        try:
            with self.opener.open(request, timeout=5) as response:
                return response.status, json.load(response)
        except HTTPError as response:
            with response:
                return response.code, json.load(response)
        except URLError:
            raise RuntimeError(f"Unable to contact local prototype for {path}") from None


def run():
    credentials = {"username": USERNAME, "password": PASSWORD}
    expected = {"username": USERNAME}
    with TemporaryDirectory(prefix="melune-account-smoke-") as root:
        env = {**os.environ, "MELUNE_DEV_DATA_DIR": root}
        subprocess.run([sys.executable, "dev_setup.py"], cwd=HERE, env=env, check=True)
        subprocess.run([sys.executable, "manage.py", "migrate", "--noinput", "--verbosity=0"],
                       cwd=HERE, env=env, check=True)
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        first = Browser(port)
        with local_server(env, port):
            assert first.request("/v1/register", credentials) == (201, expected)
            assert first.request("/v1/session") == (200, expected)
        with local_server(env, port):
            assert first.request("/v1/session") == (200, expected)
            second = Browser(port)
            assert second.request("/v1/session") == (401, {"username": None})
            assert second.request("/v1/login", credentials) == (200, expected)
            assert second.request("/v1/logout", {}) == (200, {"username": None})
            assert second.request("/v1/session") == (401, {"username": None})
            assert first.request("/v1/session") == (200, expected)
    print("Passed loopback HTTP + disk SQLite smoke test (server restart and two devices).")


if __name__ == "__main__":
    run()
