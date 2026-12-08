from devicelab.webapp import PAGE


def test_page_is_dashboard():
    assert "DEVH DeviceLab" in PAGE
    assert "/api/stream" in PAGE  # real-time SSE stream
    assert "EventSource" in PAGE
    assert "Health score" in PAGE
