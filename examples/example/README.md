# Example: Acme Corp

Generic example config for the Reliability Kit. Use this as the starting point for your own `kit.yaml`.

## Run it

`output/` here is what `rk generate` renders from this `kit.yaml`. To try it yourself:

```sh
rk init acme && cp examples/example/kit.yaml acme/kit.yaml && cd acme
rk generate --check
rk slo --slo 99.9 --total 1000000 --failed 42
rk alerts
rk incident --severity sev-2 --service checkout --summary "5xx spike" --selftest
```

## Adapt it

Copy `kit.yaml`, change the company, teams, services, stack, and `ai_policy`, then render again.
