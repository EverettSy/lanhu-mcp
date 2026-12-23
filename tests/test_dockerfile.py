"""Guard the Docker Playwright bootstrap so #140 cannot regress silently."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_installs_libatomic_before_playwright_driver():
    text = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    atomic_at = text.index("libatomic1")
    playwright_at = text.index("playwright install --with-deps chromium")
    assert atomic_at < playwright_at
    assert "apt-get update" in text
    assert "python -m playwright install --with-deps chromium" in text
    assert "PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/playwright" in text
    assert "PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/chrome-for-testing" not in text
    assert "env -u PLAYWRIGHT_DOWNLOAD_HOST -u PLAYWRIGHT_CHROMIUM_DOWNLOAD_HOST" in text
    assert "mirrors.aliyun.com/pypi/simple" in text
