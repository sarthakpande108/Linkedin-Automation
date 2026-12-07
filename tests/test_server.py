import server


def test_approval_preview_escapes_untrusted_post_content(monkeypatch):
    def unexpected_publish(_content):
        raise AssertionError("GET must never trigger publishing")

    monkeypatch.setattr(server, "post_to_linkedin", unexpected_publish)
    response = server.app.test_client().get(
        "/approve", query_string={"content": "<script>alert(1)</script>"}
    )

    assert response.status_code == 200
    assert b"&lt;script&gt;" in response.data
    assert b"<script>alert(1)</script>" not in response.data


def test_approval_post_reports_unimplemented_publishing(monkeypatch):
    def unavailable(_content):
        raise NotImplementedError(
            "LinkedIn publishing is not configured. The draft was not published."
        )

    monkeypatch.setattr(server, "post_to_linkedin", unavailable)
    response = server.app.test_client().post(
        "/approve", data={"content": "A reviewed draft"}
    )

    assert response.status_code == 501
    assert b"draft was not published" in response.data.lower()
