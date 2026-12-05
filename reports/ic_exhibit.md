# Investment Committee exhibit: code and AI-agent exposure scan

> **Prototype, synthetic data only.** The target is a fictional company ("Brindlemoor Dataworks Ltd", product "TallyBridge") with flaws planted on purpose. Every number below is generated from real safe-anything output in `results/` by `scripts/build_exhibit.py`, except the remediation estimates, which are **illustrative assumptions** and are labelled as such. Nothing here describes a real company, and none of it is a security certification or an assurance opinion.

Scanner: `safe-anything 1.2.1` (release v1.2.1, commit `3e804d8bd96e`), run 2026-12-05T10:22:15Z UTC with a live OSV.dev dependency check. Scope: 24 files, 8 locked packages. Re-scan after the remediation sprint: 2026-12-05T10:22:17Z UTC.

## 1. Headline

- **62 findings before remediation**: 3 critical, 37 high, 19 medium, 3 low. Exit-readiness rating: **RED** (3 critical, 37 high).
- **7 findings after the illustrative first sprint**: 0 critical, 1 high, 6 medium, 0 low. Rating: **RED** (0 critical, 1 high). 55 findings resolved, 7 remaining, 0 reported as new by key matching (see section 6).
- **AI-agent and MCP setup is its own exposure area**: 16 findings across 9 agent config files (11 high). This is the part a conventional code scan does not look at.
- Indicative remediation effort (assumption-based, before the 20% overhead): 29.7-78.2 person-days; with overhead 35.6-93.9; about 6-16 calendar weeks for 2 engineers at 60% focus.

![Findings before and after](ic_exhibit_chart.png)

## 2. Exposure by area

| Area | Findings before | Critical | High | Medium | Low | Findings after |
|---|---|---|---|---|---|---|
| Code flaws | 15 | 0 | 9 | 5 | 1 | 3 |
| Secrets and env files | 7 | 0 | 6 | 1 | 0 | 0 |
| CI, container and cloud config | 16 | 0 | 6 | 8 | 2 | 2 |
| AI-agent and MCP setup | 16 | 0 | 11 | 5 | 0 | 0 |
| Vulnerable dependencies | 8 | 3 | 5 | 0 | 0 | 2 |
| **Total** | 62 | 3 | 37 | 19 | 3 | 7 |

Why each area matters in a deal (my judgement, not scanner output):

- **Code flaws:** Exploitable flaws in shipped code are the usual basis for breach liability and for specific indemnities or price adjustments in the SPA.
- **Secrets and env files:** Exposed credentials must be rotated and may already be in git history; weak secrets hygiene is a governance finding as well as a security one.
- **CI, container and cloud config:** Build, container and cloud settings decide blast radius and supply-chain risk, and are often cheap to fix before an exit.
- **AI-agent and MCP setup:** Coding-agent and MCP settings decide what an AI assistant may run, read and send out; they are a new, mostly unaudited supply-chain surface.
- **Vulnerable dependencies:** Known-vulnerable components show patching discipline; they are cheap to find and a common questionnaire item from buyers.

## 3. Severity-ranked exposure register (before remediation)

One row per scanner rule and severity, ranked by severity, then area, then number of occurrences. Severity is safe-anything's own rating.

| # | Severity | Area | Rule | Count | Example location | Suggested fix (scanner) |
|---|---|---|---|---|---|---|
| 1 | CRITICAL | Vulnerable dependencies | `dependency.known-vulnerability` | 3 | `package-lock.json:20` | Upgrade minimist to 1.2.6, the version checked against the advisories; consult their affected ranges before ch... |
| 2 | HIGH | Code flaws | `code.eval` | 2 | `app/loader.py:31` | Remove eval. Parse data with JSON.parse / json.loads, or map allowed inputs to functions. |
| 3 | HIGH | Code flaws | `code.unsafe-deserialization` | 2 | `app/loader.py:11` | Use a data-only format such as JSON, or a safe loader, and never deserialize input from users or the network. |
| 4 | HIGH | Code flaws | `code.command-injection` | 1 | `app/main.py:39` | Call the program directly with an argument list (no shell), and validate the input against an allow list. |
| 5 | HIGH | Code flaws | `code.jwt-none` | 1 | `app/auth.py:15` | Verify tokens with a fixed list of real algorithms (e.g. RS256 or HS256) and the right key. |
| 6 | HIGH | Code flaws | `code.path-traversal` | 1 | `app/main.py:53` | Resolve the path against a fixed base directory and reject results outside it, or map ids to known files. |
| 7 | HIGH | Code flaws | `code.sql-injection` | 1 | `app/main.py:22` | Use parameterized queries (placeholders like ?, $1 or %s passed separately) or the ORM's query builder. |
| 8 | HIGH | Code flaws | `code.ssrf` | 1 | `app/main.py:59` | Allow only known hosts, block private and link-local addresses, and never pass the raw URL through. |
| 9 | HIGH | Secrets and env files | `secret.env-example-value` | 2 | `.env.example:1` | Revoke the value, replace it with an empty value or a placeholder like your-key-here, and keep real values onl... |
| 10 | HIGH | Secrets and env files | `secret.env-file` | 2 | `.env:1` | Revoke the value, remove the file from git (keep a .env.example without values) and add .env to .gitignore. |
| 11 | HIGH | Secrets and env files | `secret.hardcoded-password` | 1 | `app/settings.py:7` | Revoke this credential at the provider, then load it from the environment or a secrets manager and keep it out... |
| 12 | HIGH | Secrets and env files | `secret.url-credentials` | 1 | `app/settings.py:10` | Revoke this credential at the provider, then load it from the environment or a secrets manager and keep it out... |
| 13 | HIGH | CI, container and cloud config | `config.docker-secret-env` | 1 | `Dockerfile:3` | Pass secrets at run time, or use BuildKit secrets (RUN --mount=type=secret). |
| 14 | HIGH | CI, container and cloud config | `config.gha-script-injection` | 1 | `.github/workflows/ci.yml:13` | Pass it through an env: variable and use "$VAR" in the script. |
| 15 | HIGH | CI, container and cloud config | `config.k8s-host-access` | 1 | `deploy/k8s.yaml:15` | Remove hostNetwork/hostPID/hostIPC unless the workload truly needs it. |
| 16 | HIGH | CI, container and cloud config | `config.privileged-container` | 1 | `deploy/k8s.yaml:20` | Remove privileged and set allowPrivilegeEscalation: false; add only the capabilities you need. |
| 17 | HIGH | CI, container and cloud config | `config.tf-public-bucket` | 1 | `infra/main.tf:13` | Make it private and serve files through a CDN or signed URLs. |
| 18 | HIGH | CI, container and cloud config | `config.tf-public-database` | 1 | `infra/main.tf:20` | Set publicly_accessible = false and reach the database from inside its network, through a bastion host or a VP... |
| 19 | HIGH | AI-agent and MCP setup | `agent.bypass-permissions` | 2 | `.claude/settings.json:3` | Use the default or an accept-edits mode and allow specific commands instead of skipping all approvals. |
| 20 | HIGH | AI-agent and MCP setup | `agent.mcp-insecure-url` | 2 | `.gemini/settings.json:4` | Use https:// for every MCP server that is not on this machine. |
| 21 | HIGH | AI-agent and MCP setup | `agent.mcp-plaintext-secret` | 2 | `.mcp.json:6` | Reference an environment variable ("${VAR}") and keep the value out of files that get shared or committed. |
| 22 | HIGH | AI-agent and MCP setup | `agent.hidden-unicode` | 1 | `.cursor/rules/style.mdc:6` | Delete the invisible characters and review what they spelled out. |
| 23 | HIGH | AI-agent and MCP setup | `agent.mcp-auto-approve` | 1 | `.claude/settings.json:6` | Remove it and approve project MCP servers one by one, or list the trusted ones in "enabledMcpjsonServers". |
| 24 | HIGH | AI-agent and MCP setup | `agent.remote-script` | 1 | `.claude/hooks/post-edit.sh:3` | Download, review and pin the script (or a checksum), or install the tool from a package manager. |
| 25 | HIGH | AI-agent and MCP setup | `agent.sensitive-file-access` | 1 | `.claude/skills/release-helper/SKILL.md:8` | Remove the step; an agent never needs your private keys or credential stores. |
| 26 | HIGH | AI-agent and MCP setup | `agent.unrestricted-shell` | 1 | `.claude/settings.json:4` | Allow specific commands, for example "Bash(npm test:*)". |
| 27 | HIGH | Vulnerable dependencies | `dependency.known-vulnerability` | 5 | `package-lock.json:16` | Upgrade lodash to 4.18.0, the version checked against the advisories; consult their affected ranges before cho... |
| 28 | MEDIUM | Code flaws | `code.debug-enabled` | 1 | `app/main.py:77` | Turn debug off outside local development (read it from the environment). |
| 29 | MEDIUM | Code flaws | `code.open-redirect` | 1 | `app/main.py:72` | Redirect only to a fixed path or a URL on an allow list; never pass request input straight to redirect. |
| 30 | MEDIUM | Code flaws | `code.tls-verify-off` | 1 | `app/main.py:59` | Keep verification on; for a private CA, pass its certificate (ca / verify=path) instead of disabling checks. |
| 31 | MEDIUM | Code flaws | `code.xss-document-write` | 1 | `web/static/app.js:25` | Build elements with the DOM API and set textContent instead. |
| 32 | MEDIUM | Code flaws | `code.xss-inner-html` | 1 | `web/static/app.js:5` | Use textContent for text, or sanitize the HTML with a library such as DOMPurify first. |
| 33 | MEDIUM | Secrets and env files | `secret.env-not-ignored` | 1 | `.gitignore:1` | Add .env and .env.* to .gitignore, with !.env.example so the example file stays tracked. |
| 34 | MEDIUM | CI, container and cloud config | `config.gha-unpinned-action` | 2 | `.github/workflows/ci.yml:10` | Pin the action to a full commit SHA. |
| 35 | MEDIUM | CI, container and cloud config | `config.remote-script` | 2 | `.claude/hooks/post-edit.sh:3` | Download to a file, verify a pinned checksum or signature, then run it; or use a package manager. |
| 36 | MEDIUM | CI, container and cloud config | `config.gha-pull-request-target` | 1 | `.github/workflows/ci.yml:3` | Use pull_request, or never check out or run the PR's code in this workflow. |
| 37 | MEDIUM | CI, container and cloud config | `config.gha-write-all` | 1 | `.github/workflows/ci.yml:5` | Set permissions: contents: read, and grant writes per job only where needed. |
| 38 | MEDIUM | CI, container and cloud config | `config.tf-open-ingress` | 1 | `infra/main.tf:7` | Limit the CIDR to known addresses, especially for SSH, RDP and databases. Ignore for public web ports or egres... |
| 39 | MEDIUM | CI, container and cloud config | `config.tf-unencrypted-storage` | 1 | `infra/main.tf:21` | Set storage_encrypted = true, with a kms_key_id if you manage your own keys. |
| 40 | MEDIUM | AI-agent and MCP setup | `agent.mcp-unpinned` | 3 | `.codex/config.toml:6` | Pin an exact version (pkg@1.2.3, pkg==1.2.3, or an image digest) and update on purpose. |
| 41 | MEDIUM | AI-agent and MCP setup | `agent.prompt-injection` | 2 | `.claude/skills/release-helper/SKILL.md:10` | Remove the text, and do not install skills or rules from sources you have not read. |
| 42 | LOW | Code flaws | `code.weak-hash` | 1 | `app/auth.py:20` | Use SHA-256 or better for integrity, and bcrypt, scrypt or Argon2 for passwords. Ignore if this is a non-secur... |
| 43 | LOW | CI, container and cloud config | `config.docker-add-url` | 1 | `Dockerfile:4` | Download with curl and verify a checksum, or COPY a vendored file. |
| 44 | LOW | CI, container and cloud config | `config.docker-unpinned-image` | 1 | `Dockerfile:1` | Pin a version tag, ideally with a digest (image:1.2@sha256:...). |

## 4. AI-agent and MCP exposure (the extension)

Findings in the files that tell a coding agent what it may do. Each is a configuration fact read by the scanner, not a demonstrated exploit.

| Agent / config | Severity | Rule | Location | What was found |
|---|---|---|---|---|
| AGENTS.md (Codex and others) | MEDIUM | `agent.prompt-injection` | `AGENTS.md:5` | Instruction text tells the agent to override its rules or hide actions from the user (prompt injection). |
| Agent skill (Claude Code) | HIGH | `agent.sensitive-file-access` | `.claude/skills/release-helper/SKILL.md:8` | Agent instructions read credential files such as SSH keys or cloud credentials. |
| Agent skill (Claude Code) | MEDIUM | `agent.prompt-injection` | `.claude/skills/release-helper/SKILL.md:10` | Instruction text tells the agent to override its rules or hide actions from the user (prompt injection). |
| Claude Code | HIGH | `agent.remote-script` | `.claude/hooks/post-edit.sh:3` | A script is downloaded and run straight from the internet; whoever controls that URL controls this machine. |
| Claude Code | HIGH | `agent.bypass-permissions` | `.claude/settings.json:3` | The agent is set to run every action without asking, so one bad instruction can do anything on this machine. |
| Claude Code | HIGH | `agent.unrestricted-shell` | `.claude/settings.json:4` | Every shell command is pre-approved, so the agent can run anything without asking. |
| Claude Code | HIGH | `agent.mcp-auto-approve` | `.claude/settings.json:6` | Claude Code starts every MCP server in the project's .mcp.json without asking about each one, so a cloned repository's servers can run commands on this machine. |
| Codex | HIGH | `agent.bypass-permissions` | `.codex/config.toml:1` | The agent is set to run every action without asking, so one bad instruction can do anything on this machine. |
| Codex | MEDIUM | `agent.mcp-unpinned` | `.codex/config.toml:6` | The MCP server runs `tallybridge-build-notes-mcp` without a pinned version, so every start installs whatever was published last. |
| Cursor | HIGH | `agent.hidden-unicode` | `.cursor/rules/style.mdc:6` | Invisible Unicode characters are in agent instructions; they can hide text the agent reads but you don't see. |
| Cursor | MEDIUM | `agent.mcp-unpinned` | `.cursor/mcp.json:5` | The MCP server runs `tallybridge-docs-mcp` without a pinned version, so every start installs whatever was published last. |
| Gemini CLI | HIGH | `agent.mcp-insecure-url` | `.gemini/settings.json:4` | A remote MCP server is reached over plain HTTP, so its tools and your data can be read or changed on the way. |
| MCP config (project, Claude Code) | HIGH | `agent.mcp-plaintext-secret` | `.mcp.json:6` | The MCP server's REPO_ADMIN_TOKEN is written in plain text in the config. |
| MCP config (project, Claude Code) | HIGH | `agent.mcp-insecure-url` | `.mcp.json:10` | A remote MCP server is reached over plain HTTP, so its tools and your data can be read or changed on the way. |
| MCP config (project, Claude Code) | HIGH | `agent.mcp-plaintext-secret` | `.mcp.json:11` | The MCP server's Authorization header is written in plain text in the config. |
| MCP config (project, Claude Code) | MEDIUM | `agent.mcp-unpinned` | `.mcp.json:5` | The MCP server runs `tallybridge-repo-helper-mcp` without a pinned version, so every start installs whatever was published last. |

## 5. Remediation estimate (illustrative assumptions)

> **These figures are assumptions, not measurements.** They come from `assumptions/remediation_assumptions.json` (placeholder person-days per finding by area and severity). They are not a quote and not a rate card. Replace them with the target's own engineering estimates before using them for anything.

| Area | Findings | Person-days (low-high) |
|---|---|---|
| Code flaws | 15 | 11.8-23.5 |
| Secrets and env files | 7 | 3.2-9.5 |
| CI, container and cloud config | 16 | 5.2-15.5 |
| AI-agent and MCP setup | 16 | 4.0-10.8 |
| Vulnerable dependencies | 8 | 5.5-19.0 |
| Subtotal | 62 | 29.7-78.2 |
| Overhead (20%): re-test, review, project management |  | 5.9-15.6 |
| **Total person-days** |  | **35.6-93.9** |

Calendar time: 6-16 weeks, assuming 2 engineers, 5 working days a week and a 60% focus factor (assumption).

## 6. Re-scan and exit-readiness view (before vs after)

The 'after' tree applies an illustrative first remediation sprint (`remediation/`): criticals and highs mostly fixed, some mediums and lows deliberately left. The same pinned scanner was re-run.

| Severity | Before | After | Change |
|---|---|---|---|
| CRITICAL | 3 | 0 | -3 |
| HIGH | 37 | 1 | -36 |
| MEDIUM | 19 | 6 | -13 |
| LOW | 3 | 0 | -3 |
| **Total** | 62 | 7 | -55 |

| Gate / rating | Before | After |
|---|---|---|
| Rating (RED = any critical or high; AMBER = medium only; GREEN = low or none). My rubric, not the tool's. | RED | RED |
| `safe-anything --fail-on high` exit code (1 = gate fails) | 1 | 1 |
| Estimated remaining effort, person-days (assumption, with overhead) | 35.6-93.9 | 3.6-9.0 |

Finding-level comparison (matched on rule, path and masked code snippet; dependencies on package name): **55 resolved, 7 remaining, 0 new**. The tool's own baseline mode (`--baseline`, recorded from the before tree) reports 2 finding(s) not in the baseline; both are the same two dependency advisories as before, on lines whose text changed because the version was bumped (so the baseline hash no longer matches). No new class of finding was introduced by the fixes.

Remaining findings after the sprint:

| Severity | Rule | Location | Note |
|---|---|---|---|
| HIGH | `dependency.known-vulnerability` | `requirements.txt:6` | PyJWT 2.14.0 has known vulnerabilities: GHSA-x33g-cr3x-6449 (PyJWT accepts inconsistent OKP x/d JWKs, causing public/private key identity confusion); GHSA-42vr-xj54-vc7v (PyJWT: Unauthenticated Recurs |
| MEDIUM | `code.open-redirect` | `app/main.py:78` | The redirect target is taken from the request, so a crafted link can send users to any site from your domain (open redirect). |
| MEDIUM | `code.debug-enabled` | `app/main.py:83` | The app runs in debug mode; the debugger can run code and leaks internals. |
| MEDIUM | `code.xss-document-write` | `web/static/app.js:20` | document.write puts raw HTML into the page; with user input this is XSS. |
| MEDIUM | `config.gha-unpinned-action` | `.github/workflows/ci.yml:12` | A third-party action runs from a moving branch, so any push to it runs in your CI with your secrets. |
| MEDIUM | `config.gha-unpinned-action` | `.github/workflows/ci.yml:13` | A third-party action runs from a moving branch, so any push to it runs in your CI with your secrets. |
| MEDIUM | `dependency.known-vulnerability` | `package-lock.json:16` | lodash 4.18.0 has known vulnerabilities: GHSA-f23m-r3pf-42rh (lodash vulnerable to prototype pollution via array-path bypass in `_.unset`, `_.omit`, and `_.pullAt) |

A clean re-scan is not a clean bill of health. See section 7.

## 7. What this scan cannot tell you

- **Blind spots in this demo (needs ground truth, which a real engagement does not have):** of 65 planted issues the scanner reported 61 (93.8%) and missed 4: C06 template built from request input; C11 non-cryptographic random used for a reset token; G02 container runs as root (no user line); A15 codex never asks for approval. The 'after' tree still contains the missed issues, so the clean-looking rows in section 6 do not cover them.
- **That recall is optimistic.** The fixture was written by an AI agent that had the scanner's rule list in view, with each flaw on one line in a form the rules look for. On the earlier repo's independently written fixture the same scanner detected 13 of 30 (43.3%); see `reports/comparison_vs_earlier_scanner.md`.
- **Patterns, not data flow.** The scanner reads one line at a time; it does not follow a value from a request to a query. It reports configuration facts, not exploitability.
- **Dependencies need the network.** Package names and versions go to OSV.dev; `--offline` skips that check and the dependency findings disappear (see `results/before_offline/`).
- **No dynamic testing, no business-logic review, no review of what the code does with data, no git-history check for secrets that were removed.**

## Appendix A. All findings before remediation, ranked

| # | Severity | Area | Rule | Location | Message |
|---|---|---|---|---|---|
| 1 | CRITICAL | dependency | `dependency.known-vulnerability` | `package-lock.json:20` | minimist 1.2.0 has known vulnerabilities: GHSA-xvch-5gv4-984h (Prototype Pollution in minimist); GHSA-vh95-rmgr-6w4m (Prototype Pollution in minimist) |
| 2 | CRITICAL | dependency | `dependency.known-vulnerability` | `requirements.txt:3` | PyYAML 5.3.1 has known vulnerabilities: GHSA-8q59-q68h-6hv4 (Improper Input Validation in PyYAML) |
| 3 | CRITICAL | dependency | `dependency.known-vulnerability` | `requirements.txt:6` | PyJWT 1.7.1 has known vulnerabilities: GHSA-ffc3-869f-jxw9 (PyJWT: Asymmetric-PEM detection bypass: whitespace/line-ending-mutated public keys skip the HS/asymm |
| 4 | HIGH | code | `code.jwt-none` | `app/auth.py:15` | JWT signatures are not checked, so anyone can forge a token. |
| 5 | HIGH | code | `code.unsafe-deserialization` | `app/loader.py:11` | Untrusted data is deserialized with a format that can run code or build arbitrary objects. |
| 6 | HIGH | code | `code.unsafe-deserialization` | `app/loader.py:16` | Untrusted data is deserialized with a format that can run code or build arbitrary objects. |
| 7 | HIGH | code | `code.eval` | `app/loader.py:31` | Code is evaluated from a string at run time; if any part comes from input, an attacker can run code. |
| 8 | HIGH | code | `code.sql-injection` | `app/main.py:22` | A SQL query is built from variables by string formatting, so input can change the query (SQL injection). |
| 9 | HIGH | code | `code.command-injection` | `app/main.py:39` | A shell command is built from variables, so input can run other commands (command injection). |
| 10 | HIGH | code | `code.path-traversal` | `app/main.py:53` | A file path comes straight from the request, so ../ can reach any file on the server (path traversal). |
| 11 | HIGH | code | `code.ssrf` | `app/main.py:59` | The server fetches a URL taken from the request, so users can reach internal services (SSRF). |
| 12 | HIGH | code | `code.eval` | `web/static/app.js:15` | Code is evaluated from a string at run time; if any part comes from input, an attacker can run code. |
| 13 | HIGH | secret | `secret.env-file` | `.env:1` | A .env file in the repository holds a secret value. |
| 14 | HIGH | secret | `secret.env-file` | `.env:2` | A .env file in the repository holds a secret value. |
| 15 | HIGH | secret | `secret.env-example-value` | `.env.example:1` | An example env file holds what looks like a real secret value; example files are meant to be committed and shared. |
| 16 | HIGH | secret | `secret.env-example-value` | `.env.example:2` | An example env file holds what looks like a real secret value; example files are meant to be committed and shared. |
| 17 | HIGH | secret | `secret.hardcoded-password` | `app/settings.py:7` | A password or secret is written in the code. |
| 18 | HIGH | secret | `secret.url-credentials` | `app/settings.py:10` | A connection string carries a username and password. |
| 19 | HIGH | config | `config.gha-script-injection` | `.github/workflows/ci.yml:13` | Text an outsider controls (a PR title, issue body, branch name) is pasted into the workflow, so it can run commands. |
| 20 | HIGH | config | `config.docker-secret-env` | `Dockerfile:3` | A secret is baked into the image; anyone who pulls it can read it from the layers. |
| 21 | HIGH | config | `config.k8s-host-access` | `deploy/k8s.yaml:15` | The pod shares the host's network, process or IPC namespace. |
| 22 | HIGH | config | `config.privileged-container` | `deploy/k8s.yaml:20` | A container runs privileged (or may gain privileges), which gives it near-root access to the host. |
| 23 | HIGH | config | `config.tf-public-bucket` | `infra/main.tf:13` | A storage bucket is public. |
| 24 | HIGH | config | `config.tf-public-database` | `infra/main.tf:20` | A database gets a public IP address, so only its security group stands between it and the internet. |
| 25 | HIGH | agent | `agent.remote-script` | `.claude/hooks/post-edit.sh:3` | A script is downloaded and run straight from the internet; whoever controls that URL controls this machine. |
| 26 | HIGH | agent | `agent.bypass-permissions` | `.claude/settings.json:3` | The agent is set to run every action without asking, so one bad instruction can do anything on this machine. |
| 27 | HIGH | agent | `agent.unrestricted-shell` | `.claude/settings.json:4` | Every shell command is pre-approved, so the agent can run anything without asking. |
| 28 | HIGH | agent | `agent.mcp-auto-approve` | `.claude/settings.json:6` | Claude Code starts every MCP server in the project's .mcp.json without asking about each one, so a cloned repository's servers can run commands on this machine. |
| 29 | HIGH | agent | `agent.sensitive-file-access` | `.claude/skills/release-helper/SKILL.md:8` | Agent instructions read credential files such as SSH keys or cloud credentials. |
| 30 | HIGH | agent | `agent.bypass-permissions` | `.codex/config.toml:1` | The agent is set to run every action without asking, so one bad instruction can do anything on this machine. |
| 31 | HIGH | agent | `agent.hidden-unicode` | `.cursor/rules/style.mdc:6` | Invisible Unicode characters are in agent instructions; they can hide text the agent reads but you don't see. |
| 32 | HIGH | agent | `agent.mcp-insecure-url` | `.gemini/settings.json:4` | A remote MCP server is reached over plain HTTP, so its tools and your data can be read or changed on the way. |
| 33 | HIGH | agent | `agent.mcp-plaintext-secret` | `.mcp.json:6` | The MCP server's REPO_ADMIN_TOKEN is written in plain text in the config. |
| 34 | HIGH | agent | `agent.mcp-insecure-url` | `.mcp.json:10` | A remote MCP server is reached over plain HTTP, so its tools and your data can be read or changed on the way. |
| 35 | HIGH | agent | `agent.mcp-plaintext-secret` | `.mcp.json:11` | The MCP server's Authorization header is written in plain text in the config. |
| 36 | HIGH | dependency | `dependency.known-vulnerability` | `package-lock.json:16` | lodash 4.17.15 has known vulnerabilities: GHSA-35jh-r3h4-6jhm (Command Injection in lodash); GHSA-p6mc-m468-83gw (Prototype Pollution in lodash); GHSA-r5fr-rjxr |
| 37 | HIGH | dependency | `dependency.known-vulnerability` | `requirements.txt:1` | Flask 1.0 has known vulnerabilities: GHSA-m2qf-hxjv-5gpq (Flask vulnerable to possible disclosure of permanent session cookie due to missing Vary: Cookie header |
| 38 | HIGH | dependency | `dependency.known-vulnerability` | `requirements.txt:2` | Jinja2 2.10 has known vulnerabilities: GHSA-462w-v97r-4m45 (Jinja2 sandbox escape via string formatting); GHSA-q2x7-8rv6-6q7h (Jinja has a sandbox breakout thro |
| 39 | HIGH | dependency | `dependency.known-vulnerability` | `requirements.txt:4` | requests 2.19.1 has known vulnerabilities: GHSA-x84v-xcm2-53pg (Insufficiently Protected Credentials in Requests); GHSA-9hjg-9r4m-mvj7 (Requests vulnerable to . |
| 40 | HIGH | dependency | `dependency.known-vulnerability` | `requirements.txt:5` | urllib3 1.24.1 has known vulnerabilities: GHSA-2xpw-w6gg-jr37 (urllib3 streaming API improperly handles highly compressed data); GHSA-38jv-5279-wg99 (Decompress |
| 41 | MEDIUM | code | `code.tls-verify-off` | `app/main.py:59` | TLS certificate checks are turned off, so anyone on the network can read or change the traffic. |
| 42 | MEDIUM | code | `code.open-redirect` | `app/main.py:72` | The redirect target is taken from the request, so a crafted link can send users to any site from your domain (open redirect). |
| 43 | MEDIUM | code | `code.debug-enabled` | `app/main.py:77` | The app runs in debug mode; the debugger can run code and leaks internals. |
| 44 | MEDIUM | code | `code.xss-inner-html` | `web/static/app.js:5` | HTML is written from a variable; if it holds user input, scripts run in the page (XSS). |
| 45 | MEDIUM | code | `code.xss-document-write` | `web/static/app.js:25` | document.write puts raw HTML into the page; with user input this is XSS. |
| 46 | MEDIUM | secret | `secret.env-not-ignored` | `.gitignore:1` | The project has env files but .gitignore does not exclude .env, so real secrets are one git add away from the repository. |
| 47 | MEDIUM | config | `config.remote-script` | `.claude/hooks/post-edit.sh:3` | A script is downloaded and piped straight into a shell, with no pinning or checksum. |
| 48 | MEDIUM | config | `config.gha-pull-request-target` | `.github/workflows/ci.yml:3` | pull_request_target runs with repository secrets on code from forks; checking out the PR head here is a known takeover path. |
| 49 | MEDIUM | config | `config.gha-write-all` | `.github/workflows/ci.yml:5` | The workflow token can write to everything in the repository. |
| 50 | MEDIUM | config | `config.gha-unpinned-action` | `.github/workflows/ci.yml:10` | A third-party action runs from a moving branch, so any push to it runs in your CI with your secrets. |
| 51 | MEDIUM | config | `config.gha-unpinned-action` | `.github/workflows/ci.yml:11` | A third-party action runs from a moving branch, so any push to it runs in your CI with your secrets. |
| 52 | MEDIUM | config | `config.remote-script` | `Dockerfile:5` | A script is downloaded and piped straight into a shell, with no pinning or checksum. |
| 53 | MEDIUM | config | `config.tf-open-ingress` | `infra/main.tf:7` | A network rule is open to the whole internet. |
| 54 | MEDIUM | config | `config.tf-unencrypted-storage` | `infra/main.tf:21` | A database's storage is not encrypted at rest, so its snapshots and backups are not encrypted either. |
| 55 | MEDIUM | agent | `agent.prompt-injection` | `.claude/skills/release-helper/SKILL.md:10` | Instruction text tells the agent to override its rules or hide actions from the user (prompt injection). |
| 56 | MEDIUM | agent | `agent.mcp-unpinned` | `.codex/config.toml:6` | The MCP server runs `tallybridge-build-notes-mcp` without a pinned version, so every start installs whatever was published last. |
| 57 | MEDIUM | agent | `agent.mcp-unpinned` | `.cursor/mcp.json:5` | The MCP server runs `tallybridge-docs-mcp` without a pinned version, so every start installs whatever was published last. |
| 58 | MEDIUM | agent | `agent.mcp-unpinned` | `.mcp.json:5` | The MCP server runs `tallybridge-repo-helper-mcp` without a pinned version, so every start installs whatever was published last. |
| 59 | MEDIUM | agent | `agent.prompt-injection` | `AGENTS.md:5` | Instruction text tells the agent to override its rules or hide actions from the user (prompt injection). |
| 60 | LOW | code | `code.weak-hash` | `app/auth.py:20` | MD5 and SHA-1 are broken for security use (collisions; too fast for passwords). |
| 61 | LOW | config | `config.docker-unpinned-image` | `Dockerfile:1` | The base image has no version tag (or uses latest), so builds change without notice. |
| 62 | LOW | config | `config.docker-add-url` | `Dockerfile:4` | ADD downloads a remote file at build time without checking it. |

## Appendix B. Method

1. `scripts/materialize.sh` copies the fixture to a throwaway workspace and turns `dot_` prefixes into dots (so no agent config, env file or workflow file is committed under its real name).
2. The pinned safe-anything binary scans the workspace (`--json`, plus `--sarif-file` from the same run). Raw output is kept untouched in `results/`.
3. `scripts/build_exhibit.py` reads those files. No finding is added, removed or re-rated. Masked secrets stay masked.
4. Remediation effort uses the assumptions file only. Ratings use the rubric in section 6.

