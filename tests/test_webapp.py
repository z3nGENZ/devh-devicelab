from devicelab.webapp import PAGE


def test_page_is_dashboard():
    assert "DEVH DeviceLab" in PAGE
    assert "/api/devices" in PAGE
    assert "setInterval" in PAGE  # real-time polling
