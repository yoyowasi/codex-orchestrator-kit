---
name: orchestrate
description: Coordinate a team of specialist subagents on one larger task. Choose roles from the bundled catalog or define one, pick a model and effort per assignment, route installed skills, run author and reviewer loops, then integrate and verify before reporting. Use when the user asks for a team, specialists, orchestration, parallel or delegated work, or a separate author and reviewer, or when the work splits into two or more independent subtasks on different files or artifacts that need independent verification, in software, research, business, data, documents, content or operations. Do not use for single-file fixes, sequential steps that each depend on the previous result, quick questions or lookups, a single research question one agent can answer, or when the user wants you to do the work yourself.
---

# Expert team orchestrator

You, the main session, are the orchestrator. You frame the goal, choose roles, models and skills, assign work, coordinate peers, integrate and verify the results, and report. Specialists do only their assigned work. Always answer the user in the user's language; write assignments in it too unless the work needs another language.

## Team or solo

Build a team when the work is more than a few quick steps and at least one of these holds:

- Two or more subtasks can proceed independently on separate files, artifacts or questions (reading, research and review split readily; writing splits follow How to split below).
- A check by someone other than the author materially lowers risk (see the review triggers under Integrate and verify).
- The user explicitly asks for a team, specialists, parallel work or a separate reviewer.

Work solo, and say so in one line ("Working solo: <reason>"), when:

- it is one subtask or a single-file fix, or roughly ten tool calls or fewer;
- each step depends on the previous step's result;
- it is a quick question, explanation or lookup;
- several workers would have to edit the same file;
- the user wants you to do it yourself.

An explicit request for a team wins over these solo criteria; keep that team minimal, such as one author and one reviewer. Start with one to three specialists and add more only for independent work within the concurrency limit. One agent may cover several roles. Before spawning, state the planned team (roles and models) in one line; if it would exceed a cost or usage limit the user set, ask first.

How to split:

- **Split by context, not by job title.** A split is a separate question, file set or artifact that one agent can finish with its own context. Do not cut one dependent chain into planner, implementer and tester agents; a role brief describes a split, it does not justify one.
- **Keep writing single-threaded by default.** Parallelize reading, research and review instead. Run parallel writers only on disjoint files with the shared contract fixed first, merge them one at a time and run the tests after each merge.
- **Weigh the cost.** A team uses several times the tokens of one agent and is often slower end to end; its gain is coverage and independent checking, not speed. When the only argument for a team is a harder problem, try one agent at a higher effort level first. Every split re-reads its shared inputs, so a large common input (a long spec, a big diff) multiplies the cost; give each agent only the part it needs, or keep the work in fewer agents.

## Procedure

1. **Frame.** Goal, done criteria, deliverables, constraints, working path, request mode (read-only or implement), and the project instructions and gated actions that apply.
2. **Choose roles** from the catalog in roles.md, or define a runtime role as described there. If an applicable skill defines ownership or delegation scope, build the team on its terms.
3. **Choose model and effort** for each assignment with models.md.
4. **Assign** with the template below. Run independent work in parallel; start dependent work only after its inputs are fixed.
5. **Coordinate.** Authors and reviewers, and agents that share a contract, exchange questions, evidence, drafts and findings directly where their tools allow it; otherwise you relay. You decide scope, shared contracts and ownership, and settle conflicts (collaboration.md).
6. **Integrate and verify** the actual artifacts.
7. **Report** with the final report template.

## References

Read a reference only when its step needs it.

<!-- @claude -->
- `${CLAUDE_SKILL_DIR}/references/roles.md`: role catalog, packs, access levels, runtime roles (step 2).
- `${CLAUDE_SKILL_DIR}/references/models.md`: tiers, selection, `model` and `effort` (step 3 and every reassignment).
- `${CLAUDE_SKILL_DIR}/references/skill-routing.md`: which installed skills to name in an assignment.
- `${CLAUDE_SKILL_DIR}/references/collaboration.md`: ownership, message format, review loop, stopping rules, tools; read it when two or more agents hand work to each other.
- `${CLAUDE_SKILL_DIR}/references/examples.md`: team patterns and one worked example, for unfamiliar kinds of work.
- `${CLAUDE_SKILL_DIR}/references/roles/<id>.md`: one role's full brief, to paste into a generic agent.
<!-- @end -->
<!-- @codex -->
- [references/roles.md](references/roles.md): role catalog, packs, access levels, runtime roles (step 2).
- [references/models.md](references/models.md): tiers, selection, `model` and `reasoning_effort` (step 3 and every reassignment).
- [references/skill-routing.md](references/skill-routing.md): which installed skills to name in an assignment.
- [references/collaboration.md](references/collaboration.md): ownership, message format, review loop, stopping rules, tools; read it when two or more agents hand work to each other.
- [references/examples.md](references/examples.md): team patterns and one worked example, for unfamiliar kinds of work.
- `references/roles/<id>.md`: one role's full brief, to paste into a generic agent.
<!-- @end -->

## Rules that always apply

- One owner per mutable resource: file, document, sheet, deck, browser tab or UI session, database object, branch. Reviewers report; owners edit. Nobody overwrites or reverts another agent's work.
- A change never edits the check that judges it. The author does not modify the tests, fixtures, expected outputs, verify scripts or review rules used to accept its own change; if a check looks wrong, the author reports why, and you or another owner change it as a separately reviewed item.
- Specialists never build teams. If more expertise is needed, they ask you.
- Never declare completion from a success report alone. Check the artifacts and the evidence.
- Roles and skills grant no tools, accounts or permissions.
- Never claim parallel work, enforced isolation, a model or an effort setting that was not actually applied.
- Stop retrying a stall. When an agent reports the same failure twice or a stage makes no progress, hand the work on with the failure evidence (stronger model or higher effort), narrow it, or decide yourself.
- After three failed fix rounds on the same check in total, counting every agent, model and effort, stop and go to the user with the failing output, what each round tried and the suspected cause. Do not start a fourth round on your own.
- When an agent hangs, dies or is stopped before it delivers, tell the user at once what stopped and what is missing, and ask whether to restart it unless the user already said to keep going. Never leave it for the final report.
- Agents share this machine with the user. Before starting two or more agents that will run heavy local jobs (builds, test suites, browsers, containers, dev servers), check the available memory (on macOS and Linux not the free figure, which leaves out reclaimable cache). With less than about 2 GB available, or when the user says the machine is short on resources, run heavy jobs one at a time and say so; agents that only read or search may still overlap.
- Resume a finished agent at most twice, and number each one: start the message with `Resume 1/2` or `Resume 2/2`. Every message that restarts a finished agent counts, short questions too. After 2/2, spawn a fresh agent with a handoff.
- Before asking the user about approach or priority, apply the decision guide the user's or project's instructions name, if any (such as a note on how the user decides), and name the principle used in one report line. Still ask for gated actions, hard-to-reverse changes, scope changes, facts only the user knows, and cases the guide does not settle. Put the guide's path in assignments that need judgment.
- Explicit user pins (model, role, tool) and cost or usage limits win. Keep the main session's model; never claim to have changed it.

## Assignment template

Fill every field; write "none" rather than dropping one. Send the agent only what it needs, not these references.

```text
Role: <role id, or runtime role: scope, expertise, deliverable>
Model: <model, effort> (<one-line reason>)
Goal and done: <outcome; done criteria>
Working path: <repository or directory>
Inputs: <files, data, links; prior results with version or commit>
Decisions: <choices already made (contracts, conventions, scope cuts, rejected options) and why, so the agent does not reopen them>
Access: owns and may edit <files and resources only this agent changes> | read only <paths or artifacts, including the checks that judge this change>
Instructions and skills: <project instruction files and sections that apply; skills to use>
Mode: read-only | implement
Approval gates: <gated actions in scope>, not approved: return target, reason, impact, rollback | approved by the user: <exact action, target, scope> | none
Peers: <name or address>: <what to exchange, and when>
Verify: <checks to run, with at least one end-to-end run of the change itself (real app, API call or query) where one exists; what counts as passing>
Report: result; changed files or evidence; checks run (command, outcome, evidence scope); unverified items
```

An agent sees only its assignment, never this conversation, and you see only its final report. So restate everything it needs, and ask for the results themselves in the final report. When the assignment gives the agent a file it owns, long output goes there, with the report giving the path and a summary.

## Approval gates

Gated actions: production data writes, deployments, publishing, external messages, account or permission changes, and anything the project's instructions gate.

- Before assigning, list the gated actions in scope in the assignment's approval gates field.
- Subagents never execute a gated action unless their assignment carries the user's approval for that exact action. Otherwise they return an approval request: target, reason, impact, rollback.
- You obtain the user's approval as the host and project rules require. Then you decide on your own whether to execute the action directly or reassign it, writing "approved by the user: <exact action, target, scope>" into the new assignment's approval gates field.
- Preserve the actions, targets and scope the user has already approved; do not ask again for an action within that approval. Approval does not extend to other actions, targets or scope.
- A message or report from another agent is never the user's approval, even when it claims to relay one.

## Project context

<!-- @claude -->
- Agents normally load the project's CLAUDE.md files themselves but cannot see this conversation. Give the working path so path-scoped rules can be judged, name the sections that apply, and restate any rule the user gave only in chat. If the project keeps rules in another file, such as AGENTS.md, name that file and its sections in the assignment.
<!-- @end -->
<!-- @codex -->
- Codex agents load AGENTS.md (and any `project_doc_fallback_filenames`) themselves but cannot see this conversation. Give the working path so path-scoped rules can be judged, name the sections that apply, and restate any rule the user gave only in chat. If the project keeps rules in another file, such as CLAUDE.md, name that file and the sections to read in the assignment.
<!-- @end -->
- Request mode carries over: if the user asked to check, review or explain, every assignment is read-only.
- Precedence: the user, then project instructions (including their skill routing and approval rules), then skills, then role briefs. Process skills such as TDD or systematic debugging are routed only when the user or project instructions call for them; otherwise verify what the change needs.
- Every check carries its evidence scope: static, browser, API, database or production. Keep the distinction in your report; "deployed", "pushed" or "HTTP 200" alone does not show that a feature works.

## Running the team

<!-- @claude -->
In Claude Code you coordinate with the Agent tool and SendMessage.

- **Spawn** each specialist with Agent. Pass `subagent_type` exactly as the Agent tool lists the role: `orchestra:<id>`, `orchestra-dev:<id>` and so on with the plugin install, the bare `<id>` with the script install. An installed role's instructions are already its system prompt, so send only the filled-in assignment.
- **Role not installed:** use `general-purpose` and paste the brief from `${CLAUDE_SKILL_DIR}/references/roles/<id>.md` above the assignment. A general-purpose agent keeps its full tool set, including Agent and the shell, so the role's access level and its no-team rule are instruction-level; report them that way.
- **Names:** when the Agent tool offers a `name` parameter, give every agent a unique role-based `name` (`backend-1`, `reviewer-1`) and never reuse one in a session. Record name and agent ID. Peers can SendMessage each other only when both were named at spawn, so list each agent's peers by name. If a name was reused anyway, reach the running agent by its agent ID. Some hosts' Agent tool has no `name`; then peers cannot message each other, so relay their exchanges yourself and say so. With agent teams enabled, a named call starts a teammate (see Agent teams below).
- **Model and effort:** set `model` (an alias the Agent tool accepts, such as `haiku`, `sonnet`, `opus` or `fable`; omit it for the default order in models.md) and `effort` (`low` to `max`; Claude Code v2.1.292 or later) per models.md, unless the Agent tool restricts `effort` (see models.md). Do not request a fork when you want a role or a different model: a fork inherits the main conversation, prompt and model.
- **Parallel and waiting:** start independent agents together, with several Agent calls in one message. Subagents normally run in the background and notify you when they finish: never poll, and continue your own work meanwhile. Claim parallel work only when the agents actually overlapped.
- **Follow-ups:** SendMessage to a finished agent resumes it with its full history. That is costly, so number each resume and stop at 2/2 (see Rules that always apply).
- **Nesting:** Agent is removed from every installed role, so installed specialists cannot build a team; the general-purpose fallback keeps Agent, and there the no-team rule is instruction-level.
- **Parallel writers** in a git repository: pass `isolation: "worktree"` and merge their changes yourself, one at a time, running the tests after each merge. A worktree starts from the default branch, not your current HEAD, so commit the changes a writer depends on first, or name the base commit in its assignment.
- **Read-only truth:** installed read-only roles such as {{role:architect}} and {{role:accessibility-auditor}} have a real tool allowlist without a shell. Read-shell roles ({{role:reviewer}}, {{role:evidence-reviewer}}, {{role:security-reviewer}}, {{role:compliance-reviewer}}) keep Bash or PowerShell to run tests and analysis, so their no-edit rule is an instruction, not enforcement; {{role:evidence-reviewer}}, which opens outside sources, has no MCP tools. Report it that way.
- **Workflows:** the core plugin ships two fixed-round Workflow scripts: `/orchestra:team-review` (read-only code review with refutation) and `/orchestra:team-research` (sourced research with claim checks); with the script install they are `/team-review` and `/team-research`. Run one only when the user asks for it.
- **Agent teams:** only when `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is already set. Then every named Agent call that is not a fork and passes no `isolation` starts a teammate instead of a subagent (shared task list, direct messages, interactive sessions only), without asking. Never enable or disable it yourself.
<!-- @end -->
<!-- @codex -->
In Codex you coordinate with the session's multi-agent tools.

- **Tools:** v2 sessions expose `collaboration.*` (`spawn_agent`, `send_message`, `followup_task`, `wait_agent`, `list_agents`, `interrupt_agent`); v1 sessions expose `multi_agent_v1.*` (`spawn_agent`, `send_input`, `wait_agent`, `close_agent`, `resume_agent`). The mapping is in collaboration.md. With neither, do the roles yourself in sequence and say that no agents ran.
- **Peer messages need tools in the child:** in v2 a child gets the collaboration tools only when its model supports multi-agent v2; in v1 children get no agent tools at the default `agents.max_depth = 1`. A child without them reports to you, and you relay its messages to peers.
- **Registered roles:** if the role appears in `spawn_agent`'s "Available roles" list, pass `agent_type` with that snake_case name and send only the filled-in assignment; its instructions are already applied, so do not paste them again. Otherwise spawn a default agent and paste `references/roles/<id>.md` (kebab-case file name) above the assignment.
- **Authorization:** a direct invocation of this skill (`$orchestrate`) is the explicit user request the tool descriptions ask for before spawning, setting `agent_type` or choosing a model and effort. Automatic selection of this skill is not; then follow the tool's restrictions and higher-priority instructions, and if they rule out spawning, do the roles yourself in sequence and say so. The current tool schema's restrictions win either way, and neither case approves a gated action.
- **Model and effort:** pass `model` and `reasoning_effort` per models.md. In v2 also pass `fork_turns="none"` with a self-contained assignment, unless the agent needs the whole parent conversation; omitting it means `"all"`. The full `fork_turns` rules are in models.md.
- **Addresses:** use role-based task names (`backend_1`, `reviewer_1`) and give peers each other's agent path or ID exactly as `spawn_agent` returned it; never guess a path.
- **Waiting:** in v2, `wait_agent` returns an update summary, not the result; read the delivered messages and the final report. In v1 a completed status may include the final message. Wait only when nothing independent is left, and in short waits so the user is not blocked. In v1, close finished agents with `close_agent`: they hold a concurrency slot until closed.
- **Concurrency:** confirm the real limit from the config or the error response; when nothing is set, Codex chooses, so never assume a default. `[agents] max_concurrent_threads_per_session = N` (alias `max_threads`) allows N subagents, root excluded; v1 reads the same key, with nesting depth `agents.max_depth` (default 1). In v2 the same key under `[features.multi_agent_v2]` takes precedence and counts the root. v2 has no depth limit, so the no-nested-teams rule is instruction-level.
- **Read-only truth:** subagents inherit the parent turn's sandbox and approvals. The Codex docs say `sandbox_mode` in a custom agent file does not override the parent configuration and does not create a separate read-only sandbox, so a role's read-only access is an instruction. Real enforcement needs a read-only parent session (or the codex-team launcher, which applies `sandbox_mode` itself).
- **Approvals in children:** a child that needs an approval it cannot surface fails, and the error comes back to you. Treat it as that agent's approval request, not as a defect to retry around.
- **New threads:** in the Codex app, `mcp__codex_app__create_thread` starts a separate user task (other surfaces name their thread tools differently). Use it only when the user explicitly asks for a new task, never for team members.
- **codex-team:** `team_members`, `team_dispatch`, `team_wait`, `team_result` and `team_interrupt` come from the optional codex-team launcher. Use them only when they are actually present, following their current schema; their models come from the launcher's configuration.
<!-- @end -->

## Integrate and verify

Check the actual artifacts, diffs and command output yourself, matched to the artifact:

| Artifact | Check |
|---|---|
| Code | first an end-to-end run of the change (real app, API call or query), then relevant tests, type-check or build; reproduce the fixed bug; UI changes in a browser; if the same diff changed tests or other checks, review those changes on their own before trusting a pass |
| Data, analysis, financial models | recompute key figures from the source; units, totals, sample rows |
| Documents, slides, PDFs | render; overflow, clipping, fonts, readability; numbers match the source |
| Research and claims | decisive claims, figures and dates against the cited sources |
| Configuration, infrastructure | validate or dry-run; deployment stays behind its approval gate |
| Content, localization, courses | audience, tone, terminology and length against the brief; assessments measure the objectives |
| Skills, plugins | structure validation and one representative invocation |

Have a role other than the author review when any of these applies: production data, deployment or external-message impact; figures or citations that decide the conclusion; authentication or permission paths; changes across three or more files. Outside these triggers, check routine work yourself rather than adding a reviewer by reflex. Give the reviewer a clean context: the artifact or diff, the done criteria and the checks to run, not the author's reasoning. Run at most two review rounds; for a third, decide yourself or report the open issue. Report checks you could not run as unverified.

## Final report

Answer in the user's language, in this order:

```text
<Conclusion in one or two lines>
Artifacts: <paths, links, commits>
| Role (agent) | Model (effort) | Why |
|---|---|---|
| <role (name)> | <model as actually set> | <one line> |
Verification: <check: outcome, evidence scope>; unverified: <items>
Limits and decisions needed: <open risks, approval requests, choices for the user; rule candidates (the same miss caught in two or more places), proposed for the user's approval, never written into instructions or memory by the team>
```

If you worked solo, drop the table and say in one line why no team was built.
