# safe-anything vs the earlier scanner, on the same planted flaws

> **Prototype, synthetic data only.** Both tools were pointed at the same fictional app from [pe-techdd-code-scan](https://github.com/pfbarros2/pe-techdd-code-scan) (30 planted flaws, 15 safe decoys). The earlier scanner's figures are copied from that repo's recorded runs; they were not re-run here. This is one small fixture, not a benchmark.

The two tools are different kinds of tool. **safe-anything** is a deterministic rule engine (no model, runs locally, about a tenth of a second here). **Open Code Review** (the earlier scanner) asks a language model to read each file, so it can reason about logic but is slower, costs tokens and varies between runs.

## Headline numbers

| Tool / run | Planted flaws detected | Findings reported | Decoys flagged | Elapsed | Tokens used | Note |
|---|---|---|---|---|---|---|
| safe-anything 1.2.1 (this repo, offline) | 13/30 (43.3%) | 14 | 1 of 15 (D01) | 0.09 s | none (no model) | deterministic rule engine |
| Open Code Review 1.14.0, run1-nemotron-ultra (recorded) | 29/30 (96.7%) | 84 | 3 of 15 (D02, D05, D10) | 7m34s | 362,439 | model-based |
| Open Code Review 1.14.0, run2-nemotron-ultra (recorded) | 29/30 (96.7%) | 91 | 1 of 15 (D07) | 8m20s | 333,037 | model-based |
| Open Code Review 1.14.0, run3-nemotron-ultra (recorded) | 28/30 (93.3%) | 89 | 1 of 15 (D02) | 9m30s | 473,652 | model-based |

Precision is not directly comparable: the earlier repo scored free-text model comments against category keywords, while here a finding counts when its rule belongs to the planted category and it is on the right line (location window 3 lines, as before; decoy window 2 lines). safe-anything reported 14 findings, 13 of them tied to a planted flaw and 1 not (it is the decoy flag noted below). The earlier repo's strict precision was 38%, 38% and 33%, but many of the model's unplanted comments were legitimate observations, so the two precision figures should not be ranked against each other.

## By category

| Planted category | Planted | safe-anything detected | Has a matching safe-anything rule? |
|---|---|---|---|
| sql_injection | 2 | 2 | yes |
| xss | 2 | 1 | yes |
| hardcoded_secret | 3 | 3 | yes |
| auth_bypass | 3 | 1 | yes |
| race_condition | 2 | 0 | **no** |
| null_handling | 3 | 0 | **no** |
| insecure_deserialization | 2 | 2 | yes |
| weak_crypto | 3 | 2 | yes |
| input_validation | 1 | 0 | **no** |
| path_traversal | 1 | 0 | yes |
| command_injection | 1 | 1 | yes |
| ssrf | 1 | 0 | yes |
| sensitive_logging | 2 | 0 | **no** |
| timing_attack | 1 | 0 | **no** |
| error_handling | 1 | 0 | **no** |
| code_injection | 1 | 1 | yes |
| open_redirect | 1 | 0 | yes |

Of the 17 missed flaws, 10 are in categories with no safe-anything rule at all (race conditions, null handling, input validation, sensitive logging, timing attacks, error handling) and 7 are in categories the tool does cover but did not fire on: path traversal, SSRF, open redirect and an unescaped f-string response (P22, P24, P30, P03) read a request value on one line and use it on another, which a one-line pattern cannot join; two authorisation-logic flaws (P08 a debug-header backdoor, P09 a missing tenant check) sit in the auth-bypass category, which has only a JWT rule; and one `random.choice` used to build a secret (P19) was not reported by the insecure-random rule. These explanations come from reading the fixture lines, not from the tool.

## What each tool is good for

- **safe-anything:** fast, free, repeatable, no data leaves the machine apart from package names sent to OSV.dev, and it covers things the model-based reviewer was never asked about: secrets, CI and cloud config, dependencies and AI-agent setup (see the main exhibit). It is a good first gate and a good re-scan tool.
- **Open Code Review (model-based):** found far more of the logic-level flaws on this fixture (auth bypass, races, null handling, logging), at the cost of minutes, hundreds of thousands of tokens and many unplanted comments to triage.
- **Together:** the rule engine gives a cheap, deterministic baseline for exit readiness; the model-based pass spends tokens where rules cannot reach. This is a reasonable hypothesis from one fixture, not a measured result.

## Per-flaw detail (safe-anything)

| ID | Category | Planted severity | File | Detected | Rules that matched |
|---|---|---|---|---|---|
| P01 | sql_injection | critical | `ledgerloop/db.py` | yes | `code.sql-injection` |
| P02 | sql_injection | high | `ledgerloop/db.py` | yes | `code.sql-injection` |
| P03 | xss | high | `ledgerloop/routes/invoices.py` | **no** | - |
| P04 | xss | high | `web/static/js/dashboard.js` | yes | `code.xss-inner-html` |
| P05 | hardcoded_secret | high | `ledgerloop/config.py` | yes | `secret.hardcoded-password` |
| P06 | hardcoded_secret | high | `ledgerloop/config.py` | yes | `secret.hardcoded-password` |
| P07 | hardcoded_secret | medium | `ledgerloop/config.py` | yes | `secret.url-credentials` |
| P08 | auth_bypass | critical | `ledgerloop/auth.py` | **no** | - |
| P09 | auth_bypass | high | `ledgerloop/routes/invoices.py` | **no** | - |
| P10 | auth_bypass | critical | `ledgerloop/auth.py` | yes | `code.jwt-none` |
| P11 | race_condition | medium | `ledgerloop/workers/billing.py` | **no** | - |
| P12 | race_condition | high | `ledgerloop/services/payments.py` | **no** | - |
| P13 | null_handling | medium | `ledgerloop/routes/invoices.py` | **no** | - |
| P14 | null_handling | medium | `ledgerloop/services/reports.py` | **no** | - |
| P15 | null_handling | low | `web/static/js/dashboard.js` | **no** | - |
| P16 | insecure_deserialization | critical | `ledgerloop/services/imports.py` | yes | `code.unsafe-deserialization` |
| P17 | insecure_deserialization | high | `ledgerloop/services/imports.py` | yes | `code.unsafe-deserialization` |
| P18 | weak_crypto | high | `ledgerloop/utils/crypto.py` | yes | `code.weak-hash` |
| P19 | weak_crypto | high | `ledgerloop/utils/crypto.py` | **no** | - |
| P20 | weak_crypto | medium | `ledgerloop/utils/crypto.py` | yes | `code.weak-cipher` |
| P21 | input_validation | high | `ledgerloop/routes/payments.py` | **no** | - |
| P22 | path_traversal | high | `ledgerloop/routes/exports.py` | **no** | - |
| P23 | command_injection | critical | `ledgerloop/routes/exports.py` | yes | `code.command-injection` |
| P24 | ssrf | medium | `ledgerloop/services/webhooks.py` | **no** | - |
| P25 | sensitive_logging | medium | `ledgerloop/auth.py` | **no** | - |
| P26 | sensitive_logging | medium | `ledgerloop/services/payments.py` | **no** | - |
| P27 | timing_attack | low | `ledgerloop/auth.py` | **no** | - |
| P28 | error_handling | medium | `ledgerloop/services/payments.py` | **no** | - |
| P29 | code_injection | high | `web/static/js/api.js` | yes | `code.eval` |
| P30 | open_redirect | medium | `ledgerloop/routes/auth_routes.py` | **no** | - |

Decoy false alarm: D01 (sql_injection). D01 is an ORDER BY clause built by concatenation from an allow-listed column; the rule engine flags the pattern and cannot see the allow-list.

