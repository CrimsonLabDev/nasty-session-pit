from lib.update_notice import github_release_url, is_newer, update_status


def test_version_order():
    assert is_newer("v1.22.0", "1.21.0")
    assert not is_newer("v1.21.0", "1.21.0")
    assert not is_newer("v1.20.9", "1.21.0")
    assert not is_newer("1.2", "1.2.0")


def test_status_hides_when_missing_or_untrusted(monkeypatch):
    monkeypatch.setattr("lib.update_notice.latest_release", lambda repo: None)
    assert update_status("1.21.0", "CrimsonLabDev/nasty-session-pit") == {"update": False}

    monkeypatch.setattr(
        "lib.update_notice.latest_release",
        lambda repo: {"version": "v9.0.0", "url": "https://evil.example/release"},
    )
    assert update_status("1.0.0", "CrimsonLabDev/nasty-session-pit") == {"update": False}


def test_status_reports_a_newer_github_release(monkeypatch):
    url = "https://github.com/CrimsonLabDev/nasty-session-pit/releases/tag/v1.22.0"
    monkeypatch.setattr(
        "lib.update_notice.latest_release",
        lambda repo: {"version": "v1.22.0", "url": url},
    )
    assert update_status("1.21.0", "CrimsonLabDev/nasty-session-pit") == {
        "update": True,
        "version": "v1.22.0",
        "url": url,
    }
    assert github_release_url("CrimsonLabDev/nasty-session-pit", url)
