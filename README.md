# SubnetPulse — Bittensor subnet health & anomaly analyzer

**2026 Bittensor Global Hackathon (HackQuest) — Track 2: Developer Tools & Infrastructure**
Solo entry by aried.muse. New work built during the hackathon (started 2026-12-29); no pre-existing code. MIT licensed.

Validators, miners, and subnet owners pick subnets largely blind: raw metagraph numbers don't say whether a subnet is healthy, concentrating weight, or earning emissions it can't justify. SubnetPulse turns per-subnet metrics into **one auditable 0–100 health score with an explainable breakdown, anomaly flags, severity, and snapshot-to-snapshot deltas** — zero dependencies, offline, read-only. No wallet, no keys, no signing, no network calls.

## Quick start (Python 3.10+, standard library only)

```sh
git clone https://github.com/aried-muse/subnetpulse && cd subnetpulse
./demo.sh                                            # full 60-second demo + tests
python3 subnetpulse/pulse.py subnetpulse/sample.json
python3 subnetpulse/pulse.py subnetpulse/sample.json --previous subnetpulse/previous.json
python3 subnetpulse/pulse.py subnetpulse/sample.json --format markdown   # or json / html
python3 subnetpulse/pulse.py subnetpulse/sample.json --fail-on-alert     # exit 2 → CI/alert hook
```

Sample output (illustrative fixture data, not live chain data):

```
SN  1 Apex                 health= 89.0 [ok] flags=none
SN 44 Score                health= 81.2 [ok] flags=none
SN 99 ExampleWeak          health= 20.8 [critical] flags=low-active,weight-concentration/collusion-risk,few-validators,high-emission-low-health
3 subnets, 1 alerting (1 critical).
```

## How the score works (no black box)

`health = active_ratio×40 + weight_entropy×30 + min(miners/200,1)×20 + max(0,1−latency_ms/2000)×10`

Every JSON row includes `score_breakdown`, so any score can be re-derived by hand. Flags: `low-active` (<50% active), `weight-concentration/collusion-risk` (normalized weight entropy <0.30), `few-validators` (<5), `high-emission-low-health` (>10% emission share while health <50). Severity: `critical` / `warn` / `ok`. With `--previous`, each row gains `health_delta`, `new_flags`, `resolved_flags` — the "what changed since yesterday" view operators actually act on.

## Input format

JSON list (or `{"subnets": [...]}`), one object per subnet: `netuid`, `name`, `miners`, `validators`, `emission_share` (0–1), `active_ratio` (0–1), `weight_entropy` (0–1 normalized), `latency_ms`. Any exporter that can emit these fields (metagraph snapshot, taostats-style API, own indexer) can feed it; the analyzer itself never touches the network or a wallet.

## Tests

`python3 -m pytest tests/ -q` — 5 tests: sample scores/flags, breakdown sums to health, delta + new-flag detection, bad-input clamping, CLI exit codes/formats.

## Roadmap / go-to-market

1. Live metagraph exporter (read-only) so snapshots need no manual JSON.
2. Hosted dashboard + alert webhooks (Telegram/Discord/email) on severity change — freemium: free CLI forever, paid hosted alerts/API for validator teams.
3. Historical backtesting of flags against emission/price outcomes to tune thresholds openly.

## Layout

- `subnetpulse/pulse.py` — analyzer (score, flags, deltas, text/JSON/Markdown/HTML reports)
- `subnetpulse/sample.json`, `previous.json` — illustrative fixtures
- `tests/test_pulse.py`, `demo.sh`, `PITCH.md`, `demo.mp4` (captioned, no voice/face)
