# MCoder on codex

Install this complete adapter directory as the host's native plugin/package, including its manifest and entrypoint. `skills/mcoder` holds the standalone runtime, catalog, license notices and offline `GUIDE.html`. Install the discovery entries `skills/mcoder-python`, `skills/mcoder-typescript-react`, `skills/mcoder-rust`, `skills/mcoder-ponytail`, `skills/mcoder-test-quality`, `skills/mcoder-data`, `skills/mcoder-library-docs`, `skills/mcoder-web-platform` beside it, in the same skills folder: each holds only a SKILL.md that runs the runtime of `skills/mcoder`. Open `skills/mcoder/GUIDE.html` for this release's illustrated decision graph and commands. The universal fallback is `python mukade.py` inside that folder. See README.md in the source project for current verification limits.

This package absorbs these skills or plugins: `python-patterns`, `python-testing`, `python-reviewer`, `python-review`, `coding-standards`, `react-patterns`, `react-testing`, `react-performance`, `vite-patterns`, `typescript-reviewer`, `react-reviewer`, `react-build-resolver`, `react-review`, `react-build`, `react-test`, `rust-patterns`, `rust-testing`, `rust-reviewer`, `rust-build-resolver`, `rust-review`, `rust-build`, `rust-test`, `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `test-gap-analysis`, `supabase-postgres-best-practices`, `redis-core`, `redis-connections`, `silent-failure-hunter`, `ponytail-task-to-pr`, `modern-web-guidance`, `messaging`, `rabbitmq-production`, `rabbitmq-expert`. If any is installed on this host, switch it off: hosts pick a skill by its description, and an installed original competes with MCoder for the same requests.

`policy.md`, the Mukade system section and then the declared policy, registers automatically through `SessionStart` and `SubagentStart` in `hooks/hooks.json`, which the root `plugin.json` declares in its `com.openai` extension (Codex 0.175.0 or later: see Install), adding developer instructions on startup, resume, clear, compaction, fork and subagent creation. Codex's own hook trust review and feature policy still apply. Install or load the complete adapter as a native plugin/package; copying only its skills does not load the policy. The factory never edits host configuration or changes permissions.

## Install

```sh
codex plugin marketplace add <path of this folder>
codex plugin add mcoder@mcoder
```

Then open `/hooks` in Codex, trust this plugin's hooks and start a new thread. Codex skips every plugin's hooks until its user reviews them, and asks again when a release changes them, so what this release declares is not active on Codex until that review. No package can skip it. The hooks are declared in the `com.openai` extension of the root `plugin.json` (discovered live on Codex CLI 0.177.3, where they were listed for review in `/hooks`; not trusted or run there). Codex releases before 0.175.0 load no hooks from a plugin with a root manifest (read in the Codex source), so they need Codex 0.175.0 or later.
