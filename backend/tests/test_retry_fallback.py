from retry_fallback.service import call_with_retry


def test_retry_success():
    result = call_with_retry(
        service_name="test_success",
        operation=lambda: {"hasil": "berhasil"},
        fallback=lambda: {"hasil": "fallback"},
        max_retries=1,
        base_delay=0
    )

    assert result["data"] == {"hasil": "berhasil"}
    assert result["source"] == "primary"
    assert result["fallback"] is False


def test_fallback_after_retries():
    def failed_operation():
        raise ConnectionError("Simulasi koneksi gagal")

    result = call_with_retry(
        service_name="test_fallback",
        operation=failed_operation,
        fallback=lambda: {"hasil": "fallback berhasil"},
        max_retries=2,
        base_delay=0
    )

    assert result["data"] == {"hasil": "fallback berhasil"}
    assert result["source"] == "fallback"
    assert result["fallback"] is True