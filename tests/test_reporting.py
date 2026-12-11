from droidrecon.reporting import build_report, save_report


def sample_report():
    return build_report(
        {"platform": "test", "collected_at": "2026-01-01T00:00:00+00:00"},
        {"available": True, "count": 1, "packages": ["com.example.test"]},
        {"hostname": "test-device", "dns_resolvers": ["1.1.1.1"]},
    )


def test_build_report_has_expected_sections():
    report = sample_report()
    assert report["tool"] == "DroidRecon"
    assert "device" in report
    assert "package_inventory" in report
    assert "network" in report


def test_save_report_creates_json_and_text(tmp_path):
    json_path, txt_path = save_report(sample_report(), tmp_path)
    assert json_path.exists()
    assert txt_path.exists()
    assert '"DroidRecon"' in json_path.read_text()
    assert "DROIDRECON SECURITY INVENTORY" in txt_path.read_text()
