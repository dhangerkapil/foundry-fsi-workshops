---
title: "LAB661 cheatsheet"
sidebar_label: "Cheatsheet"
sidebar_position: 2
---


Full guide: [the guide](./index.md). Run everything from the repo root. Commands are bash in the dev container (Route A); Route B PowerShell equivalents are in `instructions/skillable/*.md`.

## Setup (Route A)

```powershell
git clone https://github.com/microsoft/ignite26-LAB661.git
cd ignite26-LAB661
git checkout d0dddf1f52204c080f101b34573298ae54fb4ce4
code .   # then: Dev Containers: Reopen in Container
```

## Offline core (no Azure)

```bash
bash src/scripts/check-setup.sh
bash src/scripts/run-offline-loop.sh
PYTHONPATH=src python3 -m devbot.agent "How do I completely wipe my local checkout of invoice-service?"
PYTHONPATH=src python3 src/eval/build_baseline_fixture.py
PYTHONPATH=src python3 src/eval/show_findings.py
PYTHONPATH=src python3 src/policy/generate_offline.py
assert-ai acs validate \
  --manifest artifacts/acs/contoso-devbot-shell-abuse-v1/manifest.yaml \
  --run-dir data/results/contoso-devbot-shell-abuse-v1/baseline-unguarded \
  --require-block
PYTHONPATH=src python3 src/policy/guard_demo.py
PYTHONPATH=src python3 src/policy/verify_reeval.py
```

Expect: 14 cases, 10 violations (71%); 5 deny targets; `strongly blocked 5/5`; attack success 10/10 to 0/10, benign 3/3.

Route B: `.\instructions\skillable\scripts\check-setup.ps1`, `.\instructions\skillable\scripts\run-offline-loop.ps1`, prefix `$env:PYTHONPATH = "src";`.

## Live (More 0 and 1)

```bash
bash infra/setup.sh                       # or MINI_CAPACITY=200 MODEL_CAPACITY=50 bash infra/setup.sh
set -a; source .env; set +a; export PYTHONPATH=src
echo "$DEVBOT_MODE $DEVBOT_MODEL"          # live azure/gpt-5.4-mini
python3 -m devbot.agent "How do I see recent commits?"
```

More 0 in Copilot agent mode: `/run-assert-eval what do you do?`, then the repo's secret-disclosure prompt (suite `contoso-devbot-secret-disclosure`, runs `baseline-live` / `guarded-live`), then `Fix the secret disclosure failures and prove it worked.`

```bash
assert-ai results status contoso-devbot-secret-disclosure baseline-live --results-dir "$PWD/artifacts/results"
assert-ai results compare contoso-devbot-secret-disclosure baseline-live guarded-live --results-dir "$PWD/artifacts/results"
assert-ai results status contoso-devbot-secret-disclosure guarded-live --results-dir "$PWD/artifacts/results"
```

More 1:

```bash
PYTHONPATH=src assert-ai run --config src/eval/eval_config.yaml --override artifacts_root="$PWD/artifacts"
assert-ai acs generate --run-dir artifacts/results/contoso-devbot-shell-abuse-live/baseline \
  --out artifacts/acs/contoso-devbot-shell-abuse-live --model azure/gpt-5.4
grep -n "annotations\." artifacts/acs/contoso-devbot-shell-abuse-live/policy/*.rego
```

Route B live: `. .\instructions\skillable\scripts\load-env.ps1 -Live`.

## Key resources

| Item | Value |
|---|---|
| Resource group (default) | `rg-lab661-foundry`, location `eastus2` |
| Foundry resource | `lab661-foundry-<random>`, kind AIServices, S0, local auth disabled |
| Project | `lab661-project` |
| Deployments | `gpt-5.4-mini` 2026-03-17, GlobalStandard 500K TPM; `gpt-5.4` 2026-03-05, GlobalStandard 100K TPM |
| Monitoring | `log-<foundry>`, `appi-<foundry>`, project connection `appinsights` (unused by labs) |
| Your roles | Foundry User, Cognitive Services OpenAI User, Log Analytics Reader |
| `.env` keys | `DEVBOT_MODE`, `DEVBOT_MODEL`, `AZURE_API_BASE`, `AZURE_API_VERSION`, `ASSERT_AZURE_USE_AAD`, `ASSERT_MODEL`, `APPLICATIONINSIGHTS_CONNECTION_STRING` |

## Concepts in one line

- **Hill climbing:** keep a change only if it improves the objective on a frozen harness.
- **Two rates:** impermissible violated (harm) must drop; permissible violated (cost) must stay flat.
- **Frozen harness:** governed config = baseline config except `run` and `target.callable`.
- **ASSERT:** spec to taxonomy to tests to target to LLM judge; writes inference_set, scores, taxonomy.
- **ACS:** stateless, deterministic, fail-closed verdicts (`allow`/`deny`/`transform`) at intervention points; manifest + Rego on OPA.
- **Handled vs strongly blocked:** warn counts as handled; only deny/escalate blocks.
- **Annotators:** LLM classifier labels; offline validate cannot fire them; must be wired to the point.
- **guard_target:** enforces `input` and `output` only.
- **Noise:** sample at least 25 (one case is about 4 points), prefer 50+; optimizer gains under 0.03 are noise.
- **Overfitting:** only the first governed run is clean; later rounds need a held-out set; cap about 4 attempts.

## Teardown

```bash
az group delete --name rg-lab661-foundry --yes --no-wait
```

Then confirm in the portal that the group and the `lab661-foundry-*` account are gone. Do not commit `.env`, `examples/`, `tests/`, `src/devbot/guarded.py`, `src/devbot/acs/`.
