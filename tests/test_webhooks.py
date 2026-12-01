"""Webhook in uscita: firma HMAC, retry e configurazione."""

from __future__ import annotations

import json
import threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from devicehub.config import Settings
from devicehub.store import TelemetryStore
from devicehub.webhooks import (
    WebhookDeliveryError,
    WebhookNotConfigured,
    WebhookRejected,
    enqueue_webhook,
    flush_outbox,
    send_webhook,
    signature,
)


class Handler(BaseHTTPRequestHandler):
    received = {}
    payloads = []
    fail_times = 0
    attempts = 0
    reject = False

    def do_POST(self) -> None:  # noqa: N802
        Handler.attempts += 1
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        Handler.received = {
            "body": body,
            "signature": self.headers.get("X-DeviceHub-Signature"),
            "event": self.headers.get("X-DeviceHub-Event"),
        }
        Handler.payloads.append(json.loads(body)["data"])
        if Handler.reject:
            status = 400
        else:
            status = 500 if Handler.attempts <= Handler.fail_times else 200
        self.send_response(status)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args) -> None:
        return


@pytest.fixture()
def server():
    Handler.received = {}
    Handler.payloads = []
    Handler.fail_times = 0
    Handler.attempts = 0
    Handler.reject = False
    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield httpd.server_port
    httpd.shutdown()


def test_signed_webhook_with_retry(server):
    Handler.fail_times = 2
    settings = replace(
        Settings.from_env(),
        webhook_url=f"http://127.0.0.1:{server}/hook",
        webhook_secret="segreto-webhook",
        webhook_retries=2,
    )

    attempts = send_webhook(settings, "alert", {"imei": "123", "kinds": ["SOS"]})

    assert attempts == 3
    payload = json.loads(Handler.received["body"])
    assert payload["event"] == "alert"
    assert payload["data"]["imei"] == "123"
    expected = "sha256=" + signature("segreto-webhook", Handler.received["body"])
    assert Handler.received["signature"] == expected
    assert Handler.received["event"] == "alert"


def test_durable_outbox_retries_after_failure(tmp_path, server):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "outbox.db"),
        webhook_url=f"http://127.0.0.1:{server}/hook",
        webhook_secret="s",
        webhook_retries=0,
        webhook_max_attempts=3,
    )
    store = TelemetryStore(settings.db_path)
    enqueue_webhook(store, "alert", {"imei": "1"})

    Handler.fail_times = 99
    assert flush_outbox(store, settings) == {"delivered": 0, "failed": 1}
    assert store.webhook_stats()["pending"] == 1
    with store._session() as conn:
        conn.execute(
            "UPDATE webhook_outbox SET next_attempt = ?",
            ("2000-01-01T00:00:00+00:00",),
        )

    Handler.fail_times = 0
    assert flush_outbox(store, settings) == {"delivered": 1, "failed": 0}
    assert store.webhook_stats()["delivered"] == 1


def test_outbox_is_bounded(tmp_path):
    settings = replace(Settings.from_env(), db_path=str(tmp_path / "bound.db"))
    store = TelemetryStore(settings.db_path)

    assert enqueue_webhook(store, "alert", {"n": 1}, max_pending=2) > 0
    assert enqueue_webhook(store, "alert", {"n": 2}, max_pending=2) > 0
    assert enqueue_webhook(store, "alert", {"n": 3}, max_pending=2) > 0
    assert store.webhook_stats()["pending"] == 2
    assert store.webhook_stats()["overflow"] == 1
    assert store.promote_overflow(2) == 0
    assert store.promote_overflow(3) == 1
    assert store.webhook_stats()["pending"] == 3
    assert store.webhook_stats()["overflow"] == 0
    payloads = [row["payload"] for row in store.due_webhooks(10)]
    assert any('"n": 3' in payload for payload in payloads)


def test_worker_promotes_overflow_until_delivered(tmp_path, server):
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "overflow-worker.db"),
        webhook_url=f"http://127.0.0.1:{server}/hook",
        webhook_secret="s",
        webhook_retries=0,
        webhook_max_pending=2,
        webhook_max_attempts=3,
    )
    store = TelemetryStore(settings.db_path)
    for number in (1, 2, 3):
        enqueue_webhook(store, "alert", {"n": number}, max_pending=2)
    assert store.webhook_stats()["pending"] == 2
    assert store.webhook_stats()["overflow"] == 1

    first = flush_outbox(store, settings)
    second = flush_outbox(store, settings)

    assert first == {"delivered": 2, "failed": 0}
    assert second == {"delivered": 1, "failed": 0}
    assert [item["n"] for item in Handler.payloads] == [1, 2, 3]
    stats = store.webhook_stats()
    assert stats["delivered"] == 3
    assert stats["overflow"] == 0
    assert stats["pending"] == 0


def test_webhook_not_configured():
    settings = replace(Settings.from_env(), webhook_url="", webhook_secret="")

    with pytest.raises(WebhookNotConfigured):
        send_webhook(settings, "alert", {})


def test_webhook_4xx_is_not_retried(tmp_path, server):
    Handler.reject = True
    settings = replace(
        Settings.from_env(),
        db_path=str(tmp_path / "reject.db"),
        webhook_url=f"http://127.0.0.1:{server}/hook",
        webhook_secret="s",
        webhook_retries=2,
    )
    store = TelemetryStore(settings.db_path)
    enqueue_webhook(store, "alert", {})

    assert flush_outbox(store, settings) == {"delivered": 0, "failed": 1}
    assert Handler.attempts == 1
    assert store.webhook_stats()["failed"] == 1


def test_webhook_5xx_is_retried(server):
    Handler.fail_times = 99
    settings = replace(
        Settings.from_env(),
        webhook_url=f"http://127.0.0.1:{server}/hook",
        webhook_secret="s",
        webhook_retries=2,
    )
    # Il server risponde 500: qui verifichiamo solo che dopo i retry fallisca.
    with pytest.raises(WebhookDeliveryError):
        send_webhook(settings, "alert", {})
    assert Handler.attempts == 3
