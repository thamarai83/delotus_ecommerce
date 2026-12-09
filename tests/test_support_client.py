from frontend import api_client


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"ok": True}


def test_create_support_ticket_uses_signed_customer_session(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(api_client.httpx, "post", fake_post)

    result = api_client.create_support_ticket("session-123", "Need help")

    assert result == {"ok": True}
    assert captured["url"].endswith("/api/support/tickets")
    assert captured["headers"]["X-Session-ID"] == "session-123"
    assert captured["headers"]["X-Session-Signature"]
    assert captured["json"] == {
        "session_id": "session-123",
        "customer_query": "Need help",
    }


def test_support_email_send_includes_explicit_approval(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr(api_client.httpx, "post", fake_post)

    api_client.send_support_email(
        "session-123",
        "SUP-ABC123",
        "Need help",
        "support@example.test",
        True,
    )

    assert captured["url"].endswith("/api/support/gmail/send")
    assert captured["json"]["approved"] is True
    assert captured["json"]["recipient"] == "support@example.test"
