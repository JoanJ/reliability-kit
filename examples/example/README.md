# Example: Acme Corp

Generic example config for the Reliability Kit. Use this as the starting point for your own `kit.yaml`.

## Run it

From the repo root:

```sh
python3 -m reliability_kit.generate --config examples/example/kit.yaml --out /tmp/acme --check
```

Then inspect `/tmp/acme/` or run the tools against the repo config:

```sh
python3 -m reliability_kit.slo_calc --slo 99.9 --total 1000000 --failed 42
python3 -m reliability_kit.alert_audit
python3 -m reliability_kit.incident --severity sev-2 --service checkout --summary "5xx spike" --selftest
```

## Adapt it

Copy `kit.yaml`, change the company, teams, services, stack, and `ai_policy`, then render again.
