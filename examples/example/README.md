# Example: Acme Corp

Generic example config for the Reliability Kit. Use this as the starting point for your own `kit.yaml`.

## Run it

From the repo root:

```sh
python3 generate.py --config examples/example/kit.yaml --out /tmp/acme --check
```

Then inspect `/tmp/acme/` or run the tools against the repo config:

```sh
python3 10-slos/slo_calc.py --slo 99.9 --total 1000000 --failed 42
python3 20-alerting/alert_audit.py
python3 incident.py --severity sev-2 --service checkout --summary "5xx spike" --selftest
```

## Adapt it

Copy `kit.yaml`, change the company, teams, services, stack, and `ai_policy`, then render again.
