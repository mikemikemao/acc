import io

from learnpy.cli import main


def test_wc_ok(tmp_path, capsys):
    f = tmp_path / "a.txt"
    f.write_text("one two\nthree", encoding="utf-8")
    assert main(["wc", str(f)]) == 0
    out = capsys.readouterr().out
    assert "2" in out and "3" in out


def test_wc_missing_file(tmp_path):
    rc = main(["wc", str(tmp_path / "nope.txt")])
    assert rc == 1


def test_fib_output(capsys):
    assert main(["fib", "5"]) == 0
    assert capsys.readouterr().out.strip() == "0 1 1 2 3"


def test_log_ok(sample_log, capsys):
    assert main(["log", str(sample_log), "-n", "2"]) == 0
    out = capsys.readouterr().out
    assert "匹配率: 75.0%" in out
    assert "1.1.1.1" in out


def test_injected_stream(tmp_path):
    f = tmp_path / "b.txt"
    f.write_text("x", encoding="utf-8")
    buf = io.StringIO()
    assert main(["wc", str(f)], out=buf) == 0
    assert "b.txt" in buf.getvalue()