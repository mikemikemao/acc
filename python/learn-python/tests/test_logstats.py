from learnpy.logstats import analyze


def test_analyze_counts(sample_log):
    rep = analyze(sample_log.read_text(encoding="utf-8").splitlines())
    assert rep.total_lines == 4
    assert rep.matched == 3
    assert rep.ips.most_common(1) == [("1.1.1.1", 2)]
    assert rep.statuses["200"] == 2 and rep.statuses["404"] == 1
    assert rep.paths["/a"] == 2
    assert rep.match_rate == 0.75


def test_empty_log():
    rep = analyze([])
    assert rep.total_lines == 0 and rep.match_rate == 0.0