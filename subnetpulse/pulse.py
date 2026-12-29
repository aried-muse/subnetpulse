#!/usr/bin/env python3
"""SubnetPulse — Bittensor subnet health & anomaly analyzer.

Track 2 (Developer Tools & Infrastructure), 2026 Bittensor Global Hackathon.
Zero dependencies, offline, read-only: no wallet, no keys, no signing, no network.

Input: JSON list (or {"subnets": [...]}) with per-subnet fields:
  netuid, name, miners, validators, emission_share (0-1),
  active_ratio (0-1), weight_entropy (0-1, normalized), latency_ms
Optional previous snapshot (--previous) adds health delta + new/resolved flags.

Health score (0-100, fully explainable):
  active_ratio * 40 + weight_entropy * 30 + min(miners/200,1) * 20
  + max(0, 1 - latency_ms/2000) * 10
"""
import argparse, html, json, sys

THRESHOLDS = {"low_active": 0.5, "low_entropy": 0.3, "few_validators": 5,
              "high_emission": 0.10, "low_health": 50}

def _num(s, k, default=0.0):
    try: return float(s.get(k, default))
    except (TypeError, ValueError): return default

def score(s):
    parts = {
        "activity": round(min(max(_num(s, "active_ratio"), 0), 1) * 40, 2),
        "weight_entropy": round(min(max(_num(s, "weight_entropy"), 0), 1) * 30, 2),
        "miner_depth": round(min(_num(s, "miners") / 200, 1) * 20, 2),
        "latency": round(max(0.0, 1 - _num(s, "latency_ms", 9999) / 2000) * 10, 2),
    }
    health = round(sum(parts.values()), 1)
    flags = []
    if _num(s, "active_ratio") < THRESHOLDS["low_active"]: flags.append("low-active")
    if _num(s, "weight_entropy", 1) < THRESHOLDS["low_entropy"]: flags.append("weight-concentration/collusion-risk")
    if _num(s, "validators") < THRESHOLDS["few_validators"]: flags.append("few-validators")
    if _num(s, "emission_share") > THRESHOLDS["high_emission"] and health < THRESHOLDS["low_health"]:
        flags.append("high-emission-low-health")
    severity = "critical" if health < 35 or len(flags) >= 3 else "warn" if flags else "ok"
    return health, flags, parts, severity

def analyze(data, previous=None):
    if isinstance(data, dict): data = data.get("subnets", [])
    prev = {}
    if previous:
        if isinstance(previous, dict): previous = previous.get("subnets", [])
        for s in previous:
            h, f, _, _ = score(s); prev[s.get("netuid")] = (h, set(f))
    rows = []
    for s in data:
        h, f, parts, sev = score(s)
        row = {**s, "health": h, "flags": f, "score_breakdown": parts, "severity": sev}
        if s.get("netuid") in prev:
            ph, pf = prev[s["netuid"]]
            row["health_delta"] = round(h - ph, 1)
            row["new_flags"] = sorted(set(f) - pf)
            row["resolved_flags"] = sorted(pf - set(f))
        rows.append(row)
    rows.sort(key=lambda r: -r["health"])
    for i, r in enumerate(rows, 1): r["rank"] = i
    return rows

def render_text(rows):
    out = []
    for r in rows:
        delta = f" delta={r['health_delta']:+.1f}" if "health_delta" in r else ""
        out.append(f"SN{r['netuid']:>3} {str(r.get('name','')):<20} health={r['health']:>5} "
                   f"[{r['severity']}]{delta} flags={','.join(r['flags']) or 'none'}")
    alerts = [r for r in rows if r["severity"] != "ok"]
    out.append(f"\n{len(rows)} subnets, {len(alerts)} alerting "
               f"({sum(r['severity']=='critical' for r in rows)} critical).")
    return "\n".join(out)

def render_markdown(rows):
    lines = ["| Rank | Subnet | Health | Severity | Flags |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['rank']} | SN{r['netuid']} {r.get('name','')} | {r['health']} | "
                     f"{r['severity']} | {', '.join(r['flags']) or 'none'} |")
    return "\n".join(lines)

def render_html(rows):
    trs = "".join(
        f"<tr><td>{r['rank']}</td><td>SN{html.escape(str(r['netuid']))} "
        f"{html.escape(str(r.get('name','')))}</td><td>{r['health']}</td>"
        f"<td>{r['severity']}</td><td>{html.escape(', '.join(r['flags']) or 'none')}</td></tr>"
        for r in rows)
    return ("<!doctype html><meta charset=utf-8><title>SubnetPulse report</title>"
            "<h1>🍊 SubnetPulse — subnet health</h1><table border=1 cellspacing=0 cellpadding=6>"
            "<tr><th>Rank<th>Subnet<th>Health<th>Severity<th>Flags" + trs + "</table>")

def main(argv=None):
    ap = argparse.ArgumentParser(description="SubnetPulse subnet health analyzer")
    ap.add_argument("input", nargs="?", default="sample.json")
    ap.add_argument("--previous", help="previous snapshot JSON for deltas")
    ap.add_argument("--format", choices=["text", "json", "markdown", "html"], default="text")
    ap.add_argument("--fail-on-alert", action="store_true", help="exit 2 if any subnet alerts (CI/alerting)")
    a = ap.parse_args(argv)
    with open(a.input) as fh: data = json.load(fh)
    previous = None
    if a.previous:
        with open(a.previous) as fh: previous = json.load(fh)
    rows = analyze(data, previous)
    print({"text": render_text, "markdown": render_markdown, "html": render_html}.get(
        a.format, lambda r: json.dumps(r, indent=2))(rows))
    if a.fail_on_alert and any(r["severity"] != "ok" for r in rows): return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
