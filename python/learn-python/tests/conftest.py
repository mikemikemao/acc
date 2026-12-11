import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture
def sample_log(tmp_path: Path) -> Path:
    p = tmp_path / "access.log"
    p.write_text(
        '1.1.1.1 - - [08/Dec/2026:10:00:00 +0800] "GET /a HTTP/1.1" 200 12\n'
        '2.2.2.2 - - [08/Dec/2026:10:00:01 +0800] "GET /b HTTP/1.1" 404 0\n'
        '1.1.1.1 - - [08/Dec/2026:10:00:02 +0800] "POST /a HTTP/1.0" 200 99\n'
        "坏行，无法解析\n",
        encoding="utf-8",
    )
    return p