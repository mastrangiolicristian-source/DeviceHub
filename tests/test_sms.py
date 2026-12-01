"""Gateway SMS HTTP: payload, token e configurazione assente."""

from __future__ import annotations

import json
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from devicehub.config import Settings
from devicehub.sms import SmsDeliveryError, SmsNotConfigured, send_sms


class Handler(BaseHTTPRequestHandler):
    received: dict = {}
    status = 200
    fail_times = 0
    attempts = 0

    def do_POST(self) -> None:  # noqa: N802
        Handler.attempts += 1
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        Handler.received = {
            "payload": json.loads(body),
            "authorization": self.headers.get("Authorization"),
        }
        status = Handler.status if Handler.attempts > Handler.fail_times else 500
        self.send_response(status)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args) -> None:
        return


@pytest.fixture()
def gateway():
    Handler.status = 200
    Handler.fail_times = 0
    Handler.attempts = 0
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/sms"
    server.shutdown()
    server.server_close()


def settings_with(url: str) -> Settings:
    return replace(
        Settings.from_env(),
        sms_url=url,
        sms_token="segreto",
        sms_to="+393331234567, +393339999999",
        sms_from="FleetHUD",
    )


def test_send_sms_payload_and_token(gateway):
    targets = send_sms(settings_with(gateway), "Allarme SOS 42.0,14.0")

    assert targets == ["+393331234567", "+393339999999"]
    payload = Handler.received["payload"]
    assert payload["to"] == targets
    assert payload["text"] == "Allarme SOS 42.0,14.0"
    assert payload["from"] == "FleetHUD"
    assert Handler.received["authorization"] == "Bearer segreto"


def test_gateway_error_is_reported(gateway):
    Handler.status = 500

    with pytest.raises(SmsDeliveryError):
        send_sms(settings_with(gateway), "prova")


def test_retry_then_success(gateway):
    Handler.fail_times = 2
    settings = replace(settings_with(gateway), sms_retries=2)

    targets = send_sms(settings, "prova retry")

    assert targets
    assert Handler.attempts == 3


def test_missing_configuration():
    settings = replace(
        Settings.from_env(), sms_url="", sms_to="", sms_token=""
    )

    with pytest.raises(SmsNotConfigured):
        send_sms(settings, "prova")
