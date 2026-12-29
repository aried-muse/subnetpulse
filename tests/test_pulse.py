import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "subnetpulse"))
from pulse import analyze, score, main

SAMPLE = json.loads((pathlib.Path(__file__).parents[1] / "subnetpulse/sample.json").read_text())

def test_sample_scores():
    rows = analyze(SAMPLE)
    assert [r["health"] for r in rows] == [89.0, 81.2, 20.8]
    assert rows[0]["flags"] == [] and rows[0]["severity"] == "ok"
    assert rows[-1]["severity"] == "critical" and len(rows[-1]["flags"]) == 4

def test_breakdown_sums_to_health():
    for s in SAMPLE:
        h, _, parts, _ = score(s)
        assert abs(sum(parts.values()) - h) < 0.11

def test_delta_and_new_flags():
    prev = json.loads((pathlib.Path(__file__).parents[1] / "subnetpulse/previous.json").read_text())
    weak = [r for r in analyze(SAMPLE, prev) if r["netuid"] == 99][0]
    assert weak["health_delta"] < 0 and "low-active" in weak["new_flags"]

def test_clamps_bad_input():
    h, f, _, _ = score({"active_ratio": 5, "weight_entropy": -1, "miners": 10**6,
                        "validators": 0, "emission_share": 0, "latency_ms": -5})
    assert 0 <= h <= 100

def test_cli_fail_on_alert(tmp_path=None):
    p = str(pathlib.Path(__file__).parents[1] / "subnetpulse/sample.json")
    assert main([p]) == 0
    assert main([p, "--fail-on-alert"]) == 2
    assert main([p, "--format", "markdown"]) == 0
    assert main([p, "--format", "html"]) == 0
