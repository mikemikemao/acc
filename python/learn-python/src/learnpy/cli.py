"""命令行入口：只做参数解析、IO 和输出，不含业务逻辑。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from learnpy import __version__
from learnpy.errors import LearnpyError
from learnpy.fib import fib_iter
from learnpy.logstats import analyze
from learnpy.textstats import count_text


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="learnpy", description="Python 学习示例 CLI")
    p.add_argument("--version", action="version", version=f"learnpy {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    wc = sub.add_parser("wc", help="统计文件行/词/字符")
    wc.add_argument("files", nargs="+", type=Path)

    fib = sub.add_parser("fib", help="打印斐波那契数列")
    fib.add_argument("n", type=int)

    log = sub.add_parser("log", help="分析 access 日志")
    log.add_argument("path", type=Path)
    log.add_argument("-n", "--top", type=int, default=5)
    return p


def run_wc(files: Sequence[Path], out) -> int:
    rc = 0
    for path in files:
        try:
            stats = count_text(path.read_text(encoding="utf-8", errors="replace"))
        except OSError as e:
            print(f"learnpy: {path}: {e.strerror or e}", file=sys.stderr)
            rc = 1
            continue
        print(f"{stats}  {path}", file=out)
    return rc


def run_log(path: Path, top: int, out) -> int:
    try:
        rep = analyze(path.read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError as e:
        print(f"learnpy: {path}: {e.strerror or e}", file=sys.stderr)
        return 1
    print(f"匹配率: {rep.match_rate:.1%} ({rep.matched}/{rep.total_lines})", file=out)
    print("TOP IP  :", rep.top_ips(top), file=out)
    print("状态码  :", dict(sorted(rep.statuses.items())), file=out)
    print("TOP URI :", rep.paths.most_common(top), file=out)
    return 0


def main(argv: Sequence[str] | None = None, out=None) -> int:
    """入口。out 可注入 StringIO 便于测试。"""
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "wc":
            return run_wc(args.files, out)
        if args.cmd == "fib":
            print(" ".join(map(str, fib_iter(args.n))), file=out)
            return 0
        if args.cmd == "log":
            return run_log(args.path, args.top, out)
    except LearnpyError as e:
        print(f"learnpy: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())