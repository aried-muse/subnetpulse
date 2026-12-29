# SubnetPulse — short pitch (Track 2: Developer Tools & Infrastructure)

**Problem.** Bittensor has 100+ subnets competing for emissions, stake, miners, and validators — but health signals are scattered raw numbers. Weight concentration (collusion/copying risk), dying activity, and high emissions on weak subnets are invisible until they cost someone money.

**Product.** SubnetPulse is a zero-dependency, read-only analyzer that converts per-subnet metrics into one explainable 0–100 health score (activity 40, weight entropy 30, miner depth 20, latency 10), anomaly flags (low-active, weight-concentration/collusion-risk, few-validators, high-emission-low-health), severity levels, and snapshot deltas showing what changed. Outputs text/JSON/Markdown/HTML and an alert exit code for CI/cron. No wallet, no keys, no network — safe to run anywhere.

**Who pays.** Validator/miner teams choosing where to deploy, subnet owners watching their own health, and stakers screening subnets. Free open-source CLI builds trust and adoption; hosted dashboard + alert webhooks + API is the paid tier.

**Why now / why Bittensor.** As emissions concentrate and subnet count grows, monitoring/analytics is exactly the infrastructure gap Track 2 names. An auditable score (breakdown in every row) beats opaque rankings.

**Status.** Working prototype + tests + demo, built solo during the hackathon, $0 spent. Next: read-only live metagraph exporter, hosted alerts, threshold backtesting.
