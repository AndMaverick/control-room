# The AndMaverick Control Room

An executive Control Room for AI under pressure. See the architecture, the failure paths, and the cost of decisions made without operating control.

**Live: https://andmaverick.github.io/control-room/**

You have a $12 million AI program. Choose a global investment bank, a sovereign government program, or an AI company scaling to 10 million users. Introduce a failure and watch five AndMaverick tools respond in your browser. The scenario uses synthetic data. The tools execute real code, show their inputs and outputs, and let you verify the source against GitHub.

| Incident | Tool that runs | What it does here |
|---|---|---|
| Cost escalation | [model.ledger](https://github.com/AndMaverick/model.ledger) | Records usage events, flags spend spikes, reports budget breaches |
| Input compromise | [guard.rails](https://github.com/AndMaverick/guard.rails) | Scores a prompt injection, redacts PII, returns a policy verdict |
| Performance degradation | drift.watch (proprietary; its published MIT baseline, v0.1.0, runs here from [py/drift_watch](py/drift_watch/__init__.py)) | PSI and KS drift on evaluation scores and label mix |
| Jurisdictional exposure | [sovereign.map](https://github.com/AndMaverick/sovereign.map) | Checks data flows against residency rules |
| Economic deterioration | [roi.lens](https://github.com/AndMaverick/roi.lens) | Re-runs the return as a range, before and after |

Two more rooms share the same identity: **The Receipts** (an archive of public professional record, each entry labelled with what kind of evidence it is) and **The Million Dollar Question** (your own assumptions through model.ledger, roi.lens and build.buy, with a downloadable executive report).

## ProofGate

**Make every AI-generated pull request earn its merge.** [Try the live demo](https://andmaverick.github.io/control-room/proof-gate/demo.html).

[ProofGate](proof-gate/README.md) checks whether the actual Git diff stayed inside its approved scope, then produces a PASS/HOLD receipt reviewers can keep.

## Honest by construction

- **Synthetic data, real execution.** Scenario inputs are made up and seeded. Results are produced by the tools. The page tags each item as a scenario input, an executed result, or arithmetic done by the harness, with the formula shown.
- **Nothing is hard-coded to look live.** Change an assumption and the numbers change. The test suite checks that displayed headlines match the recorded tool output, and that results respond to inputs.
- **Browser equals native.** tests/browser_equals_native.py runs every scenario in Python on your machine and in the browser, and asserts identical output.
- **The code on the page is the code on GitHub.** The Verify button downloads each tool's source file from GitHub (for drift.watch, the baseline published in this repository) and compares it with the copy running in the page.
- **Limits are shown.** guard.rails is a pattern heuristic. The Control Room feeds it a paraphrased attack that it misses, on purpose.
- **Prices are synthetic tiers**, not any vendor's rates. Outputs are modelled outlooks, not forecasts or financial advice.

## Architecture

```
index.html, receipts.html, question.html     the three rooms (plain HTML, no framework)
assets/shared.js                              engine loader, formatters, link and tracking helpers
assets/control-room.js, question.js, ...      each room's interface
py/<tool>/                                    verbatim copies of the six tools used
py/control_room/engine.py                     scenarios, synthetic data, the five incidents
py/control_room/question.py                   the assessment behind The Million Dollar Question
build.py                                      regenerates manifest, runtime chunks and inlined fonts
tests/                                        harness tests, browser-versus-native equality
```

The tools are dependency-free Python, so Pyodide runs them unmodified in the visitor's browser. The harness (`py/control_room`) is the only adapter: it generates seeded synthetic events, calls the tools, and returns inputs, executed calls and derived values separately. The hosted site is plain text files with no build step. The Python runtime (Pyodide 0.26.4) and the fonts load from the jsDelivr CDN, with an integrity hash on the runtime script. `python build.py path/to/node_modules` produces a fully self-contained variant that commits the runtime as gzip and base64 text chunks and inlines the fonts, for deployments that cannot reach a CDN.

## Run it

```
python -m http.server 8000      # then open http://localhost:8000
python -I -m unittest discover -s tests -t . -v
```

## Measurement and privacy

No cookies. What a visitor explores is kept in their own browser tab (sessionStorage) so a private architecture review inquiry can carry that context, and it leaves the tab only in an inquiry the visitor chooses to submit. Third-party requests are the jsDelivr CDN (runtime and fonts) and Google Analytics, loaded in consent-denied, cookieless mode against the property already on andmaverick.com. Events are categorical and carry no personal data. Outbound links to andmaverick.com and the booking page carry `utm_source=controlroom`, a medium, a campaign (the scenario or room) and a content label for the button, plus the visitor's inbound `utm_source` as `utm_term` when they arrived from a tagged link. Attribution therefore lands in the analytics already running on andmaverick.com, and this site stores nothing itself. The Verify button, when clicked, requests files from raw.githubusercontent.com.

## Bring the same questions to your own system

The Control Room ends with a direct invitation to apply the same architectural scrutiny to your own program. A private architecture review puts your investment decision, system design, and launch gates under the same light.

The visitor completes the form, reviews exactly what accompanies it, presses **Submit inquiry** and stays inside the experience. The confirmation, "Your inquiry has been received", appears only after the inquiry service confirms receipt. If delivery fails, everything they wrote is kept and they can retry; the retry reuses the same reference so it can never count twice.

The inquiry carries a reference such as `PAR-261108-K3QZ` and the context of the visit: environment, incidents run, tools inspected, rooms visited and referral. Modeled assumptions from The Million Dollar Question are included only if the visitor ticks a box, and the service discards them unless that consent flag is true. The executive report is never attached automatically.

The service lives in [`backend/`](backend/README.md): one Supabase Edge Function that validates the inquiry, stores it in an `inquiries` table and emails it to the published address. No credential is in this repository. Until the service is deployed and its address is set in `assets/review.js`, the form falls back to composing an email, as it did before.

### Reading the funnel

| Stage | Where it is measured | What counts |
|---|---|---|
| Visit | GA4 `cr_page` with referral source and campaign | A page view in any room |
| Interactive experience | `cr_scenario`, `cr_break`, `cr_incident`, `cr_tool_inspect`, `cr_report`, `cr_complete` | Exploration, not intent |
| Review opened | `par_open` (and `par_invite_view` for the finale) | A click on the invitation. Not a lead |
| Review started | `par_start` | The visitor began filling in the form |
| Review submitted | `par_submit` | The visitor pressed Submit inquiry. Not proof of receipt |
| Submission confirmed | `par_confirmed` | The service confirmed receipt. This is a lead |
| Submission failed | `par_failed` with a reason (`delivery`, `network`, `timeout`, `rate_limited`, `validation`) | Delivery did not complete |
| Qualified, proposal, won | The `status` column of the `inquiries` table | Set by hand. Never inferred from clicks |

Events are categorical (room, scenario, challenge, scale band, attempt number). They never carry a name, email, organization, free text or modeled assumption, and GA4 runs cookieless with consent denied. GA4 reports the hostname `andmaverick.github.io` for these events, so filter by hostname to separate them from the main site.

### Recording the later stages

Every inquiry is one row in `inquiries`, keyed by its PAR reference. Open the table in the Supabase dashboard, find the reference from the notification email, and change `status` to `qualified`, `proposal`, `won`, `lost` or `declined`. The date of each stage is stamped automatically. The `inquiry_funnel` view then answers the question that matters, which entry points produce paying clients:

```sql
select * from inquiry_funnel;   -- inquiries, qualified, proposals, won, by source, campaign and room
```

Compare `par_confirmed` events in GA4 with rows in the table to catch any submission that was confirmed but not stored.

<!-- connected-work:start -->
## Connected work

Part of **Judgment** in the AndMaverick body of work. What to build, buy, fund or stop, decided before the spend.

**Next to this:**

- [proof-gate](proof-gate/README.md). A deterministic scope and evidence gate for agent-produced changes.
- [drift.watch](https://github.com/AndMaverick/drift.watch). The published drift.watch baseline runs inside the Control Room.
- [guard.rails](https://github.com/AndMaverick/guard.rails). guard.rails is one of the tools the Control Room runs, including the attack it misses on purpose.

[The whole map](https://github.com/AndMaverick/AndMaverick#how-it-connects)
<!-- connected-work:end -->
