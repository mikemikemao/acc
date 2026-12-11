"""Nginx/access 日志分析：TOP IP、状态码分布、TOP URI。"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

LINE = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[[^\]]+\] "(?P<method>\S+) (?P<path>\S+)[^"]*" (?P<status>\d{3})'
)


@dataclass
class LogReport:
    total_lines: int = 0
    matched: int = 0
    ips: Counter[str] = field(default_factory=Counter)
    statuses: Counter[str] = field(default_factory=Counter)
    paths: Counter[str] = field(default_factory=Counter)

    @property
    def match_rate(self) -> float:
        return self.matched / self.total_lines if self.total_lines else 0.0

    def top_ips(self, n: int = 5) -> list[tuple[str, int]]:
        return self.ips.most_common(n)


def analyze(lines: list[str]) -> LogReport:
    """对日志行列表做统计（不读文件，方便测试）。"""
    rep = LogReport()
    for line in lines:
        rep.total_lines += 1
        m = LINE.search(line)
        if not m:
            continue
        rep.matched += 1
        rep.ips[m["ip"]] += 1
        rep.statuses[m["status"]] += 1
        rep.paths[m["path"]] += 1
    return rep