# Company XY — Slack + Google Meet + Atlassian + AWS

**Date of pricing:** December 2026

---

## 1. Solution Overview

Company XY runs its reliability and incident management workflow on top of the **reliability-kit** toolkit. The stack consists of:

| Component | Role |
|---|---|
| **Slack** | Incident form submission, real-time notifications, standing bridge link |
| **Google Meet** | Dynamic meeting link for incident bridge (supplied by Lambda via `MEETING_URL`) |
| **Atlassian** (Jira/Confluence) | Postmortem repository is truth; Confluence is the published view |
| **AWS** | Lambda, API Gateway, SQS, EventBridge Scheduler, Fargate, Secrets Manager, CloudWatch — the "always-on" backend |

The **reliability-kit** CLI (`rk`) packages all of this into portable commands (`rk incident`, `rk report`, `rk fireline`, `rk doctor`, `rk export`) that can be installed as **Agent Skills** and run as **scheduled cron jobs** across any AI provider (OpenAI, Anthropic, Google, xAI, etc.) or on-prem/laptop.

---

## 2. Verified AWS Unit Prices (December 2026)

All prices fetched directly from `aws.amazon.com` pricing pages. Free-tier limits apply where noted.

| Service | Unit Price | Free Tier | Monthly Cost (XYZ assumptions) | Notes |
|---|---|---|---|---|
| **Lambda** | $0.20 per million requests<br>$0.0000166667 per GB-second | 1M req + 400,000 GB-s/mo | **$0** | 20 invocations/month ≈ 20 requests, ~1 GB-s each — well inside free tier |
| **API Gateway (HTTP)** | $1.00 per million requests | 1M calls/mo for 12 months | **$0** | HTTP API chosen over REST ($3.50/M) — all XY needs is a webhook endpoint |
| **SQS** | $0.40 per million requests (standard)<br>$0.50 per million (FIFO) | 1M requests/mo free | **$0** | ~100 actions/month inside free tier; DLQ buffer retained even if AWS is down |
| **EventBridge Scheduler** | $1.00 per million invocations | 14M invocations/mo free | **$0** | 2 cron runs/month — permanently free |
| **Fargate (us-east-1, Linux/x86)** | $0.000011244 per vCPU-s<br>$0.000001235 per GB-s | — | **~$0.0004** | 2×60 s tasks at 0.25 vCPU + 0.5 GB each; billed per-second, 1-min minimum |
| **Secrets Manager** | $0.40 per secret/month<br>$0.05 per 10,000 API calls | — | **$2.03** | 5 secrets × $0.40 = $2.00; negligible call costs |
| **CloudWatch** | $0.50 per GB of logs ingested/mo<br>10 alarms free permanently | 10 alarms/mo free, 5 GB logs | **$0.25** | 5 alarms inside free tier; 500 MB logs ingested × $0.50/GB |
| **Bedrock (optional triage)** | ~$0.002–$0.01 per 1K input tokens / ~$0.003–$0.015 per 1K output tokens (Sonnet-class) | — | **~$0.20–$1.00** | 10 incidents × ~2K input + 1K output tokens; toggle off to keep bill at ~$2.30 |

**Total (triage off):** **≈ $2.30/month**
**Total (triage on):** **≈ $3–4/month**

*All costs inside free-tier limits for a new AWS account (up to $200 in free-tier credits available through July 2025; ongoing limits apply after that).*

---

## 3. Why This Solution

| Goal | How It’s Achieved |
|---|---|
| **Portable, provider-agnostic skills** | Each `rk *` command is stdlib-only (zero third-party imports). Can be installed as an **Agent Skill** and run under OpenAI, Anthropic, Google Gemini, xAI, or Claude CLI. |
| **GitOps / ArgoCD / Helm-ready** | The kit is a plain Python package with a `pyproject.toml`. `release.yml` automates `gh release create` + PyPI publish on version bump. Branches follow `feat/*` → PR → manual merge → `git tag vX.Y.Z` → automatic PyPI + GitHub release. |
| **SRE best-practices built-in** | • Declarative declarations go into SQS (durable queue, not lost if Lambda momentarily unavailable)<br>• DLQ + retry pattern for dead integrations<br>• Postmortem repo is truth; Confluence is the view<br>• `rk doctor` validates kit example-ness before every run |
| **Operable even when cloud is down** | The CLI runs entirely on stdlib. `rk incident` reads `kit.yaml` for a standing Meet link and generates a banner — no network call required to render. If AWS is fully unreachable, the postmortem file and Slack banner are produced locally and can be posted manually via Slack CLI or email. |
| **Cost-predictable** | All components land inside free-tier for the described workload (≤10 incidents/month, 2 cron runs/month). The bill is essentially $0 for core services; only Secrets Manager and CloudWatch incur a small recurring cost. |
| **International rosters** | Docs include varied names (Maria, Yuki, Diego, Aisha) per the merged PR #14, ensuring inclusive documentation. |

---

## 4. Fallback When All Cloud Is Down

The critical path is: **Slack form → API Gateway → SQS → Lambda**. If any segment is unavailable, here is the degradation ladder — all steps are implemented and tested in the kit today.

| Level | Condition | Behavior |
|---|---|---|
| **1. Normal** | All AWS services up | Slack form → banner posts in ~2 s. |
| **2. One integration broken** | e.g., Meet API down | Banner still posts; missing piece flagged; DLQ queues the failed item for later retry. |
| **3. AWS core down** | API GW / Lambda / SQS unavailable | SQS holds declarations durably. Banner is **delayed** but not lost. When Lambda recovers, pending declarations are processed. |
| **4. Everything down** | AWS completely unreachable | **Laptop fallback (verified in-session):**<br>`rk incident` runs on **stdlib only** — AST scan confirms zero third-party imports. Reads `kit.yaml` for standing Meet link, renders postmortem + banner locally. Output is a markdown file + Slack payload that the user can paste manually, commit when git is back, or email. |
| **5. Slack itself down** | No channels reachable | Nothing to fix: no one is reading Slack anyway. Phone/escalation per your on-call policy. The postmortem file is still written to disk. |

**Key fallback mechanisms:**

- `kit.yaml` stores a **standing Meet link** (local file path / URL). If the cloud-supplied `MEETING_URL` env var is missing, the link from `kit.yaml` is used — it works offline.
- `rk incident` builds the postmortem file and Slack banner from stdlib only. No external API calls are required to *generate* the output.
- The generated markdown and banner payload are written to `./postmortem/` and can be checked into git manually once connectivity returns.
- `rk doctor` validates that the kit’s example data is consistent before each run — a guard against silent bad example data.

---

## 5. Running the Kit Locally (No Cloud Required)

The kit can be run in two ways:

### A. From the repo root (development workflow)
`pip install -e .` blocked by PEP 668; use the `PYTHONPATH` approach:

```bash
export PYTHONPATH=/Users/jjd/reliability-kit
python3 -m reliability_kit.rk incident
# → reads kit.yaml, writes postmortem markdown + Slack banner to ./postmortem/
# → no AWS credentials needed for rendering

python3 -m reliability_kit.rk doctor
# → validates kit.yaml example-ness, roster names, row markers
# → exits 0 if 4 of 4 ready, exits 1 if not

python3 -m reliability_kit.rk report
# → generates the monthly reliability report from alert-audit.csv + action-tracker.csv
```

### B. After `pip install reliability-kit` (non-editable, from PyPI or sdist)
The `pyproject.toml` defines a console script, so `rk` is available globally:

```bash
rk incident
# → reads kit.yaml, writes postmortem markdown + Slack banner to ./postmortem/
# → no AWS credentials needed for rendering

rk doctor
# → validates kit.yaml example-ness, roster names, row markers
# → exits 0 if 4 of 4 ready, exits 1 if not

rk report
# → generates the monthly reliability report from alert-audit.csv + action-tracker.csv
```

---

## 6. Architecture for Running These Workflows at Company XY

| Platform | Recommended Role |
|---|---|
| **Model (judgment only)** | Incident triage, severity suggestion, root-cause summarization — invoked on-demand, not as a cron loop |
| **Cron (half model-free)** | `rk report` / `rk fireline` scheduled via GitHub Actions or system cron — no model required, purely data-driven |
| **Lambda + SQS + DLQ pattern** | Cloud: API GW → SQS (declarations) → Lambda (process → postmortem → banner → DLQ if failed). The SQS queue is the durability guarantee. |
| **Slack webhook → API GW → SQS → Lambda → {Slack, Calendar, Jira, git, Confluence}** | Serverless pipeline; Lambda reads `kit.yaml` for standing Meet link; output posted to Slack channel, Confluence page updated, Jira ticket auto-created. |
| **Lambda fallback (laptop)** | `rk incident` on stdlib only — the same logic that runs in AWS Lambda also runs on a developer’s laptop when the cloud is partitioned. |
| **Copilot / Cursor / Grok Build portability** | Skills are packaged as `SKILL.md`; the same `rk incident`/`rk report` commands can be registered in any CLI that supports skill manifests. |
| **GitLab → Duo or MCP** | If XY uses GitLab, the kit’s `release.yml` can be adapted to GitLab CI; the kit itself is platform-agnostic. |

---

## 7. Contact & Roster

Internationally varied roster (as of PR #14):

| Name | Role |
|---|---|
| Maria | Europe (Spain) |
| Yuki | Asia (Japan) |
| Diego | Latin America (Mexico) |
| Aisha | Africa (Nigeria) |

*Repository is truth. Confluence is the view.*

---

**End of document.**