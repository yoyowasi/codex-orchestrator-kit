# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 2.3.0 - 2026-12-24

Verification rules from the Claude Code team's post on how it verifies AI-written code, stopping rules where the orchestrator reads them, and fixes from a month of use. The first two were merged under 2.2.2, so plugins already installed never received them; this release delivers them.

### Added

- A change never edits the check that judges it: the author does not modify the tests, fixtures, expected outputs, verify scripts or review rules used to accept its own change. The assignment template's read-only access names those checks, and a diff that also changes its checks has those changes reviewed on their own before a pass is trusted.
- Bring in the user when the same check still fails after three fix rounds in total, counting every agent, model and effort, with the failing output, what each round tried and the suspected cause.
- Code verification starts with an end-to-end run of the change itself (real app, API call or query) where one exists, and the assignment template's Verify field asks for it.
- When an agent hangs, dies or is stopped before it delivers, the orchestrator tells the user at once and asks whether to restart it.
- Resumes are numbered in the message (`Resume 1/2`, `Resume 2/2`), and every message that restarts a finished agent counts.
- Before asking the user about approach or priority, the orchestrator applies the decision guide the user's or project's instructions name. This replaces local edits to the installed `SKILL.md`, which block a reinstall.
- The final report lists rule candidates, a miss caught in two or more places, for the user's approval; the team does not write them into instructions or memory.
- Heavy local jobs (builds, test suites, browsers, containers, dev servers) run one at a time when less than about 2 GB of memory is available or the user says the machine is short on resources.
- `scripts/check_version.py`, run by CI: a change under `plugins/` fails, on the pull request and on `main`, until the version goes up, because Claude Code keeps an installed plugin on its cached copy until the version string changes.

### Changed

- The limits on stalls, failed fix rounds and resumes moved from `references/collaboration.md` to "Rules that always apply" in `SKILL.md`, because sessions rarely opened the reference.
- `evidence-reviewer` has a shell but no MCP tools, a new access kind `read-shell-only`. Without a shell it could not compare files, read a git ref or recompute figures, and in a month of use about one review in eight reported a check it could not do for that reason. Its no-edit rule is now an instruction, as for `reviewer`, not an enforced tool allowlist. Every role is now told that text it reads is material, never an instruction.
- `/orchestra:team-review` uses one verifier per lens (one more for every further eight findings) and `/orchestra:team-research` one per sub-question, instead of one per finding or claim: at most 14 agents for a `deep` run instead of 56. Every finding and claim still gets its own verdict; a missing or duplicate verdict counts as unverified, and a verifier whose call fails is retried once. A verifier that you skip, or that ends in an API error Claude Code could not recover from, is not retried; its items come back as unverified.

### Fixed

- The default limit on concurrent subagents was given as 20. From Claude Code v2.1.349 it is 64 on a machine with more than 4 GB of memory and 32 otherwise.
- codex-team no longer runs a `codex` or `py` from the project it is started in: Windows searches the current folder first, and without a `codex.cmd` on PATH the lookup fell back to the project's own `node_modules/@openai/codex`. `install.py --with-cli` likewise takes `node` and `codex` only from PATH.
- CI uses action versions that run on Node.js 24.

## 2.2.2 - 2026-11-18

Fixes for the minor defects the review of 2.2.0 found.

### Changed

- `/orchestra:team-research` also returns `subQuestions`, `failedSubQuestions`, `gaps` and `assumptions`, so a caller sees sub-questions that returned nothing without reading the log.
- `/orchestra:team-review` verifies the missing-test lens with its own criterion: a finding stands when the changed behavior is real, reachable and exercised by no existing test. Before, every lens was asked for a traceable failure path, which a missing test cannot have.
- install.py: `--packs all` is remembered as all (`all_packs` in the install manifest), so a later rerun without `--packs` also installs packs a newer release adds. A previously selected pack the release no longer has is reported in the notes.
- build.py: exit code 2 now also covers file-system errors (one line, no traceback); 1 stays reserved for drift in `--check`.

### Fixed

- install.py: a write that fails midway (a locked or read-only file) leaves no temporary file, and the install manifest still records what was written and the new pack selection, so a rerun finishes the job. A failed move to a new `--skills-dir` or `--bin-dir` keeps the previous location recorded until its files are gone.
- install.py: `config.toml` is written only when the subagent limit changes. A `config.toml` that is a file link no longer blocks every install; when it must change, the error names the link.
- install.py: on Linux and macOS, rewriting a file such as `config.toml` keeps its permission bits instead of widening them to the umask default.
- install.py: an uninstall no longer removes a directory link (a junction or symlink) that replaced a directory the install created.
- install.py: on a case-insensitive file system, a role file that differs only in case is treated as the same file (an ordinary conflict) instead of a duplicate role.
- install.py: a manifest of the other target, and a manifest that names files outside the install locations (for example after moving a home directory), fail with messages that say how to fix them, including the `--bin-dir` or `--skills-dir` to pass. `codex-team.cmd` is accepted only in the recorded or current bin directory, or, for a manifest from an earlier release without a recorded bin directory, in one of its recorded roots.
- build.py: invalid sources no longer build green. A missing or empty `SKILL.md` or `references/roles.md` for either platform, `SKILL.md` without frontmatter `name`, a missing `{{role-catalog}}`, a `short_description` outside 25 to 64 characters, roles without the five `##` headings in order or with other heading levels, an unclosed `{{` or a token missing its opening braces, a pack with no role for one of its platforms, a Workflow file not named `team-<name>.js`, role ids that YAML reads as booleans or null, and U+FEFF, U+FFFE or U+FFFF in one-line values are now build errors.
- codex-team: `team_wait` falls back to 30 seconds for a non-numeric `seconds`, returns early only for a worker that starts waiting during the call (all waiting workers are listed in `waiting`), and bounds each read by the time left so the call stays under the MCP tool timeout.
- codex-team: the MCP server answers malformed input with JSON-RPC errors (-32700, -32600), handles requests concurrently so a long `team_wait` no longer blocks other tools, and still runs `team_dispatch` and `team_interrupt` one at a time.
- codex-team: `owned_paths` fold Windows aliases (trailing dots or spaces, 8.3 names, junctions) and refuse `:`; a thread the server has unloaded no longer counts as busy because of a stale in-progress turn; and dispatch re-reads `team.json` before each write and changes only its own worker, which narrows the race with a second MCP process for the same team.

## 2.2.1 - 2026-11-18

Fixes for the four major defects a second review of 2.2.0 found.

### Fixed

- install.py: a rerun after the skills directory was moved and linked back (a junction or symlink, for example into a synced folder) no longer removes every installed skill file as an orphan. Recorded paths are compared with the planned files by their real location, so a path through the link counts as the same file.
- install.py: `--uninstall` with `--packs`, `--with-cli` or `--max-subagents` is refused. Before, `--uninstall --packs dev` ignored `--packs` and removed every pack, core included. To drop a pack, rerun the install with a smaller `--packs` list.
- codex-team: a call on a closed connection to the Codex server fails at once instead of waiting 30 seconds for a misleading timeout, and the MCP server reopens the connection on the next call, so the `team_*` tools recover after the server restarts. A call that was in flight is not retried. This corrects the 2.2.0 entry: its fix only covered a socket that was still connecting, because a WebSocket drops a send on a closed socket without an error.
- codex-team: `team_dispatch` reserves the worker's `owned_paths` before it starts the turn. Before, they were recorded only after `turn/start` answered, so when that request timed out while the turn still ran, another worker could be given overlapping paths. A request the server refused, or one that was never sent, releases the reservation.

## 2.2.0 - 2026-11-18

Nine new roles, one structure for every role's instructions, and fixes from a self-review of the repository.

### Added

- Nine roles. `dev`: legacy-modernization-engineer, data-engineer, ml-engineer, mobile-developer and ui-designer (benchmarks shipped products, open-source design systems and design galleries, and removes the generic AI-made look). `business`: project-manager and compliance-reviewer (read-shell, no legal advice). `content`: copy-editor and ux-writer.
- Neighboring roles hand the matching work to the new roles (for example product-manager hands schedules and risks to project-manager, database-engineer hands pipelines to data-engineer).

### Changed

- Every role's instructions follow one structure: Before you start, Method, Deliverable, Quality checks, Handoffs and boundaries. Each role now names the checks, ordered steps, output fields and scales of its profession instead of short general rules; ownership and boundaries between existing roles are unchanged, except the work they now hand to the new roles (see Added).
- Roles share the same scales: `blocker | major | minor` for review findings, `critical | high | medium | low` for security findings, `must | should | could | won't` for priorities and `supported | partly supported | unsupported | unverifiable` for checked claims.
- docs/architecture.md documents the role instruction structure; the role template in `references/roles.md` uses it.
- The Workflow scripts use the shared scales. `/orchestra:team-review` rates its correctness and missing-test lenses `blocker | major | minor` and its security lens `critical | high | medium | low` (one order: blocker with critical, major with high); before, every lens used the security scale, which contradicted the reviewer role's own instructions. `/orchestra:team-research` uses `supported | partly supported | unsupported | unverifiable` and confidence `confirmed | likely | possible`, the scales of the researcher and evidence-reviewer roles it runs; a claim whose verifier failed or gave no correction is now `unverifiable` (was `unverified`).
- Common role rules: a handoff to a role the assignment does not name as a peer goes to the orchestrator as a request, because that role's pack may not be installed.
- docs/architecture.md lists `roles.md` among the skill references and documents role-specific status scales.

### Fixed

- install.py: `--target all` with the same directory for the Codex and Claude Code homes is refused before writing. Before, both targets shared one install manifest, the second overwrote the first, and a rerun or `--uninstall` then failed on the other target's files.
- install.py: an uninstall removes only the recorded `created_dirs` that lie on the way to, or inside, an install location, like every other path it touches.
- codex-team: `start` takes the project path only from a leading argument that is not a flag, so `codex-team start --headless` uses the current directory instead of a project named `--headless`; a project path after a flag is refused with a hint instead of being ignored.
- codex-team: an unknown command prints the help and exits with status 1 instead of 0.
- codex-team: when the Codex server cannot be spawned, the hidden supervisor process now stops instead of polling forever.
- codex-team: a request on a closed connection, or a failed `initialize`, no longer leaves a timer or socket that keeps short commands such as `status` running.
- codex-team: a worker role file that sets a model outside the team models is refused before the server starts, with the role named.
- Tests: `team-review` now runs against a mocked runtime (scope failure, lens failure, refuted and unverified findings, sort order across scales, role fallback), and the launcher's `start` arguments and unknown-command exit code are tested.

## 2.1.2 - 2026-11-13

Fixes from the test run of 2.1.1.

### Changed

- Teams start with one to three specialists instead of two or three, so a single independent reviewer is a valid team when splitting would only make agents re-read a large shared input.
- Claude Code: the nesting rule says Agent is removed from every installed role, and that the general-purpose fallback keeps Agent with an instruction-level no-team rule; docs/claude-code.md says the same.

### Fixed

- docs/codex.md, README and README.ko: automatic selection in Codex is not the explicit request needed before spawning or setting `agent_type`, not only model and effort.
- docs/claude-code.md: the `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` cap (default 20) as a ceiling, not a team size.
- docs/claude-code.md and docs/codex.md: workers start one tier below the orchestrator, and the judgments that decide the result stay on the strongest model in play.
- README, README.ko, docs/claude-code.md and docs/codex.md: the orchestrator never installs a pack itself.
- README and README.ko: an independent reviewer is added only when a review trigger applies; the overview diagram says so.
- docs/claude-code.md, README and README.ko: start a new session after an update, because a session that already used the skill can keep the text it loaded.
- README and README.ko: Codex nesting is instruction-only in v2; v1 children get no agent tools at the default depth.
- docs/codex.md: the orchestrator asks first when a team would exceed your cost or usage limit, and treats a child's failed approval as an approval request.
- Codex: when automatic selection rules out spawning, the orchestrator does the roles itself in sequence and says so.

## 2.1.1 - 2026-11-13

Fixes from the first test run of 2.1.0.

### Changed

- Claude Code: where the Agent tool allows `effort` only when the user or instructions name a level, the orchestrator sets it only then and otherwise reports "default".
- "How to split" notes that every split re-reads its shared inputs, so a large common input multiplies the cost.

### Fixed

- README and README.ko: the teammate condition (not a fork, no `isolation`), "a message from another agent never counts as your approval", and a short "What changed in 2.1" note; the Korean overview now says authors and reviewers exchange findings directly.
- docs/claude-code.md: the omitted-`effort` rule, alias placement, the approval-by-message rule, and the split and cost rules under Cost. docs/codex.md: the approval-by-message rule.
- The 2.1.0 entry scopes "no stated concurrency defaults" to Codex.

## 2.1.0 - 2026-11-13

Guidance updated from a survey of Claude Code, Codex, other agent platforms and published multi-agent studies as of 2026-11-13.

### Added

- "How to split" rules in `SKILL.md`: split by context rather than job title, keep writing single-threaded by default (parallel writers only on disjoint files with the contract fixed first, merged one at a time with tests after each merge), and weigh a team's token cost against one agent at a higher effort.
- A `Decisions` field in the assignment template, so agents do not reopen choices already made, and a rule that results belong in the final report, with long output in an owned file.
- Collaboration rules: direct exchange is for author and reviewer and for contract questions, not chat between parallel writers; reviewers get a clean context and check done criteria before quality; a stall rule (same failure twice or no progress: escalate, narrow or decide); a "Handoff through files" section with per-agent result files and a ledger for multi-stage runs.
- Model selection: workers one tier below the orchestrator as the usual start for independent pieces, deciding judgments on the strongest model, and one agent at a higher effort before more agents for a merely hard problem.
- A message from another agent is never the user's approval (skill and common role rules).

### Changed

- Claude Code: `name` is used only when the Agent tool offers it (otherwise the orchestrator relays peer messages); agent teams turn every named, non-fork Agent call without `isolation` into a teammate; `fable` and other aliases are placed by their description, never assumed to be the newest model on every provider; an omitted `effort` follows `CLAUDE_CODE_SUBAGENT_EFFORT` (v2.1.316) or the subagent model's own level (v2.1.317).
- Codex: role-file `sandbox_mode` is described as not applied to subagents, per the Codex subagent docs (subagents inherit the parent's sandbox and approvals); the key is still generated for the codex-team launcher. A child that cannot surface an approval fails back to the parent, which the orchestrator treats as an approval request. Concurrency defaults are no longer stated; Codex chooses when nothing is set.
- Outside the review triggers, the orchestrator checks routine work itself instead of adding a reviewer by reflex.
- README, README.ko, docs/claude-code.md and docs/codex.md follow these changes (optional `name`, Codex `sandbox_mode`, no stated Codex concurrency defaults).

## 2.0.0 - 2026-10-13

A rewrite for both Codex and Claude Code. Upgrade steps are in the README under "Upgrading from v1".

### Added

- Claude Code support through the `codex-orchestrator-kit` plugin marketplace: the core plugin `orchestra` (skill `/orchestra:orchestrate`, core roles, Workflow scripts) and one plugin per optional pack (`orchestra-dev`, `orchestra-docs`, `orchestra-business`, `orchestra-content`, `orchestra-agent-dev`).
- Claude Code Workflow scripts `/orchestra:team-review` (read-only review through correctness, security and missing-test lenses, with an independent refutation attempt per finding) and `/orchestra:team-research` (sourced research with a per-claim source check). Each stage uses the installed role agent and falls back to a general agent with a role brief.
- Claude Code coordination in the skill: named subagents that message each other with SendMessage, worktree isolation for parallel writers, and agent teams only when the user has already enabled them.
- Role packs `core`, `dev`, `docs`, `business`, `content`, `agent-dev` and `codex-only`, with `core` installed by default.
- An access level per role (`write`, `read-shell`, `read-only`), mapped to Claude Code tool settings and Codex `sandbox_mode`, with documentation of what each level really enforces on each platform.
- A single source in `src/` and the `scripts/build.py` generator, with `--check` for drift in CI. Generated files are committed; `docs/architecture.md` is the contract.
- A brief for every role in the skill (`references/roles/<id>.md`), so a role that is not installed can run in a generic agent.
- Solo-versus-team criteria, an assignment template, a final report template and approval-gate rules in `SKILL.md`, plus team patterns and a worked example in `references/examples.md`.
- Installer options `--target codex|claude|all`, `--packs`, `--claude-home`, `--uninstall`, `--prune-legacy` and `--no-with-cli`; an install manifest with SHA-256 hashes in `<home>/orchestrator-kit/install-manifest.json`; notes for unmanaged role files, files and a launcher left by earlier releases (`unmanaged_roles`, `legacy_files`).
- `--dry-run` reports the whole plan, including conflicts, without needing `--force`; reruns keep the `--skills-dir` and `--bin-dir` of the previous install; uninstall removes the directories the installs created once they are empty.
- Configurable models for the codex-team launcher: `start --models`, `CODEX_TEAM_MODELS` and `CODEX_TEAM_COORDINATOR_MODEL`. The launcher uses a built-in coordinator brief when no `orchestrator` role is installed.
- `README.ko.md`, `docs/claude-code.md`, `docs/codex.md`, `LICENSE` (MIT) and this changelog.
- CI steps for the generated-file check and the workflow scripts, on Ubuntu and Windows with Python 3.11 and 3.12.

### Changed

- Skill text, role instructions, launcher messages and the README are in English. The orchestrator still answers in the user's language.
- 35 roles (33 on Claude Code). Role descriptions exist in one place, and the role catalog in `references/roles.md` is generated from them.
- The Codex installer installs only the `core` roles unless `--packs` selects more, and later runs reuse the installed packs and launcher choice.
- Codex model policy: a direct invocation of the skill (`$orchestrate`) delegates the choice and later reassessment of subagent model and effort to the orchestrator, without approval for routine choices; automatic selection of the skill does not. Explicit user pins, cost limits and the tool's current restrictions still win, and the delegation never approves a gated action. Omitting `model` uses `[agents] default_subagent_model` when it is set; role files never pin a model.
- Codex collaboration guidance covers both v2 (`collaboration.*`) and v1 (`multi_agent_v1.*`) tools, uses registered roles through `agent_type`, and explains which concurrency keys include the main agent.
- Process skills (test-driven development, systematic debugging, verification-before-completion, brainstorming) are routed only when the user or project instructions call for them.
- Specialists return an approval request (target, reason, impact, rollback) for gated actions instead of executing them. An approval covers the actions, targets and scope the user approved, is not asked for again within them, and does not extend beyond them.
- `tools/codex-team` moved to `extras/codex-team` as an optional, Windows-only, Codex-only experimental launcher. `docs/cli-team.md` became `extras/codex-team/README.md`, and the launcher tests moved to `extras/codex-team/team.test.mjs`.
- `.gitattributes` keeps every generated text type at LF line endings.

### Removed

- The `orchestrator` role. The main session is the orchestrator, and its rules live in `SKILL.md`.
- The `template-author` role, merged into `skill-author`.
- Role TOML files inside the skill (`references/roles/*.toml`) and `references/workflows.md`.
- The hard-coded `gpt-6-sol` and `gpt-6-astra` models in the launcher code. They remain the default configuration.

### Fixed

- Access claims match enforcement: Claude Code `read-only` roles use a real tool allowlist without a shell, `read-shell` roles keep a shell so their no-edit rule is an instruction, and Codex `sandbox_mode` is advisory because current Codex source gives spawned agents the parent session's permissions.
- Specialists may carry out a gated action only when their assignment states the user's approval for that exact action; otherwise they return an approval request.
- `fork_turns` guidance matches the current Codex behavior: only `"none"` and `"all"`, omission means `"all"`, and a full-history fork inherits the parent's model and effort, so model and effort are set only with `"none"`.
- The build rejects directory links and Windows junctions at generated roots or along output paths before it writes or deletes anything.
- The installer refuses to change `--skills-dir` while modified files remain in the previous skills directory, and refuses to remove files whose path resolves outside the installation location through a directory link.
- `/orchestra:team-research` treats a `partial` verdict without a nonempty corrected claim as unverified: the claim leaves the verified, citable claims and reaches the synthesis only in the list of claims that failed verification.
- Registered Codex roles no longer get their instructions pasted a second time.
- Role names are rendered for each platform (snake_case in Codex, kebab-case in Claude Code) instead of being mixed.
- Skill routing no longer assumes Codex-only skills on Claude Code.
- Updates and uninstalls change only files the installer recorded and that are unchanged since install, and refuse install-manifest entries outside the places the installer writes.
- The `codex-team.cmd` launcher shim is written in the console code page, so paths with non-ASCII characters (for example a Korean user name) work.
- `codex-team start --roles` without a value and `codex-team status` before any team was started print a clear error.

## 1.x - 2026-09-23 to 2026-10-01

Untagged releases on `main`: Codex only, with Korean skill and role text. Summarized from the commit history.

- 2026-10-01 (`1828ebe`): model selection builds light, general and frontier candidates from the models the spawn tool currently offers instead of fixed model names.
- 2026-09-27 (`d61b92a`): the installer sets `[agents] max_concurrent_threads_per_session = 12` when no limit is configured, keeps an existing limit, and adds `--max-subagents`.
- 2026-09-24 (`c1baabf`): skill routing separates live Excel workbooks from spreadsheet files and Google Sheets, and the app-operator role prefers an app's own skill or connector before UI or browser automation.
- 2026-09-24 (`4752ca9`): 37 roles; model, collaboration, skill-routing and workflow references; model and effort chosen per assignment.
- 2026-09-23 (`f623486`): first release with the `$orchestrate` Codex skill, 20 roles, `scripts/install.py` and the Windows `codex-team` multi-window launcher.
