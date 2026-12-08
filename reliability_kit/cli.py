"""`rk` — single entry point for Reliability Kit commands.

    rk init my-kit && cd my-kit
    rk generate --check
    rk incident --severity sev-2 --service checkout --summary "5xx spike"
    rk alerts | rk fireline | rk slo --slo 99.9 --total 1000000 --failed 42 | rk report
"""
from __future__ import annotations

import importlib
import sys

COMMANDS = {
    "init": ("init", "Create a kit directory: kit.yaml + every template"),
    "generate": ("generate", "Render every template with your kit.yaml"),
    "incident": ("incident", "Declare an incident: postmortem, Slack banner, channel"),
    "alerts": ("alert_audit", "Score every alert: keep / downgrade / kill"),
    "export": ("export", "Write alert decisions as Prometheus/Datadog/Kibana manifests"),
    "fireline": ("fireline", "This week's Fireline rotation + Monday agenda"),
    "slo": ("slo_calc", "SLI, error budget, burn rate and policy verdict"),
    "doctor": ("doctor", "Validate kit setup: check example data, roster names, row markers"),
    "report": ("report", "Monthly reliability report from the kit's CSVs"),
}


def version() -> str:
    try:
        from importlib.metadata import version as dist_version
        return dist_version("reliability-kit")
    except Exception:  # running from a source checkout without installing
        return "unknown (not installed)"


def usage() -> str:
    lines = ["usage: rk <command> [options]", "", "commands:"]
    lines += [f"  {name:<10} {desc}" for name, (_, desc) in COMMANDS.items()]
    lines += ["", "Run `rk <command> --help` for options. Commands work on the kit",
              "directory: $RK_KIT_DIR, or the current directory."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(usage())
        return 0
    if argv[0] in ("-V", "--version"):
        print(f"rk {version()}")
        return 0
    name, rest = argv[0], argv[1:]
    if name not in COMMANDS:
        print(f"rk: unknown command '{name}'\n\n{usage()}", file=sys.stderr)
        return 2
    module = importlib.import_module(f"reliability_kit.{COMMANDS[name][0]}")
    sys.argv = [f"rk {name}", *rest]
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
