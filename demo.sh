#!/bin/sh
# SubnetPulse 60-second demo — no keys, no network, no wallet.
set -e
cd "$(dirname "$0")"
echo "== SubnetPulse: subnet health + anomaly flags =="
python3 subnetpulse/pulse.py subnetpulse/sample.json
echo
echo "== Change since previous snapshot =="
python3 subnetpulse/pulse.py subnetpulse/sample.json --previous subnetpulse/previous.json
echo
echo "== Markdown report (dashboards / alerts) =="
python3 subnetpulse/pulse.py subnetpulse/sample.json --format markdown
echo
echo "== Tests =="
python3 -m pytest tests/ -q 2>/dev/null || python3 -c "
import sys; sys.path.insert(0,'tests'); import test_pulse as t
t.test_sample_scores(); t.test_breakdown_sums_to_health(); t.test_delta_and_new_flags(); t.test_clamps_bad_input(); t.test_cli_fail_on_alert(); print('5 tests passed')"
