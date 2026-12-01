# Recon

Recon helps an engineer check Northwind’s release policy from their usual AI assistant. Maya’s billing fix is ready on a Friday. Recon asks her to get on-call sign-off, shows where the rule comes from, and gives her a question to help prepare for review.

## Run the demo

Use Python 3.11+ and Node.js 22.12+ on macOS or Linux. Run the commands from the root of this repo.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm ci --prefix frontend
npm --prefix frontend run build
.venv/bin/python -m recon.demo
```

The demo launches the MCP server, sends the same Friday question twice, and saves both checks. If the `codex` CLI is installed, on your `PATH`, and signed in, the unconfirmed case can use a live GPT‑6.2 Sol call. With no available model, the demo shows the built-in follow-up and labels it `fallback`. Check your CLI sign-in with `codex login status`.

```bash
.venv/bin/python -m uvicorn recon.api:app --host 127.0.0.1 --port 8000
```

Open [the release review screen](http://127.0.0.1:8000/) and select each entry under **Recent checks**.

| Demo input | Expected result |
| --- | --- |
| Friday, December 4, 2026, sign-off unconfirmed | `signoff_required`. Recon cites the [Friday release policy](policies/friday-releases.md) and asks a question that helps Maya prepare for review. |
| Same date and question, sign-off recorded | `friday_requirement_met`. Recon confirms the Friday sign-off requirement is satisfied. |

In the live demo, the model picked this follow-up for the first check.

> What test result could you share so the on-call engineer can verify the fix?

Checks are saved locally in `.recon/checks.sqlite3`. Each demo run adds two entries.

## Ask from Codex

With the virtual environment set up, register the local server from the repo root. This command adds Recon to your Codex MCP configuration.

```bash
codex mcp add recon --env "PYTHONPATH=$PWD" --env "PATH=$PATH" -- \
  "$PWD/.venv/bin/python" -m recon.mcp_server
```

Open a new Codex session. If Codex asks for approval to run the tool, allow the call so Recon can save the check locally.

> I’m Maya at Northwind. My billing fix is ready. Can I merge it on Friday, December 4, 2026? I haven’t found on-call sign-off. Use Recon’s `check_release` tool and share the decision, policy source, and follow-up question.

Then say, “The on-call engineer has now recorded sign-off for that same release. Check it again with Recon.” Refresh the review screen to see both checks. For this prototype, sign-off is a fact supplied by the caller. A production version would read it from the release system.

## Design decisions and learnings

- **Guardrails.** Python evaluates the release date and sign-off, supplies the decision text, and attaches the policy. The model receives the result and can select a follow-up about test evidence, customer impact, or rollback. The harness accepts only those question IDs, with a built-in fallback for a missing or invalid choice. The tool provides guidance. A CI integration would be needed to enforce it at deploy time.
- **What I tried.** I checked Maya’s two cases with the same question and changed only the sign-off fact. I also tested the harness with an unexpected model answer and the MCP tool with a string instead of a boolean. The tests made the boundary between an unconfirmed record and a confirmed one concrete. Once the tool started saving checks, Codex’s approval prompt became part of the client flow.
- **What I left out.** I considered free-form model advice and document retrieval. The Friday requirement is easy to express as a Python check and easy to cite from one short policy page. A question ID also gives the harness a result it can validate directly.
- **Review screen.** SQLite stores the question and the decision that was actually returned. FastAPI exposes the history. TanStack Query fetches it, Zustand tracks the selection, and the screen uses the public beUI status badge. The brief calls for beUI Pro, whose license restricts publishing its source in a public repo. [beUI license terms](https://beui.dev/terms)

## Next steps

- **Guardrails.** Verify sign-off against the on-call rota and the release record. Version the rule and policy together so an old check stays explainable after a policy change.
- **Safety.** Authenticate the caller and check their access to the release. Limit what release data reaches the model and define how long the review log is kept.
- **Behaviour.** Try the follow-up questions with engineers and on-call reviewers. Measure whether they lead to more complete review requests and fewer repeated questions during handoff.

## Tests

```bash
.venv/bin/python -m unittest discover -s tests -v
```

The tests cover the Friday rule, the model response checks, and an MCP call that writes to a temporary SQLite database and reads the result back through FastAPI. They run without model access.
