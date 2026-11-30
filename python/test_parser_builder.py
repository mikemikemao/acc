import pytest
from parser_builder import build_parser 
from parser_builder import parse



# ---------- 默认值 ----------
def test_defaults():
    a = parse()
    assert a.mode == "interactive" #与c++ 功能一致 不一致直接AssertionError
    assert a.task is None
    assert a.provider == "ollama"
    assert a.output is None


# ---------- 正常传参 ----------
def test_all_args():
    a = parse("--mode", "ablation", "--task", "测一下",
              "--provider", "kimi", "--output", "r.json")
    assert a.mode == "ablation"
    assert a.task == "测一下"
    assert a.provider == "kimi"
    assert a.output == "r.json"


# ---------- 等号写法 ----------
def test_equals_form():
    a = parse("--mode=ablation")
    assert a.mode == "ablation"


# ---------- 非法 mode 会退出 ----------
def test_invalid_mode_exits(capsys):
    with pytest.raises(SystemExit) as e:
        parse("--mode", "wrong")
    assert e.value.code == 2                 # argparse 用 2 表示参数错误
    assert "invalid choice" in capsys.readouterr().err


# ---------- 未知参数会退出 ----------
def test_unknown_arg_exits(capsys):
    with pytest.raises(SystemExit):
        parse("--nope")
    assert "unrecognized arguments" in capsys.readouterr().err


# ---------- --help 会打印到 stdout 并退出 0 ----------
def test_help_prints_and_exits(capsys):
    with pytest.raises(SystemExit) as e:
        parse("--help")
    assert e.value.code == 0
    out = capsys.readouterr().out
    assert "--mode" in out
    assert "--provider" in out


# ---------- 直接看 Namespace ----------
def test_namespace_to_dict():
    a = parse("--mode", "single")
    assert vars(a) == {
        "mode": "single",
        "task": None,
        "provider": "ollama",
        "output": None,
    }