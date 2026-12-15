# MCoder on pi

Install this complete adapter directory as the host's native plugin/package, including its manifest and entrypoint. `skills/mcoder` holds the standalone runtime, catalog, license notices and offline `GUIDE.html`. Install the discovery entries `skills/mcoder-python`, `skills/mcoder-typescript-react`, `skills/mcoder-rust`, `skills/mcoder-ponytail`, `skills/mcoder-test-quality`, `skills/mcoder-data`, `skills/mcoder-library-docs`, `skills/mcoder-web-platform` beside it, in the same skills folder: each holds only a SKILL.md that runs the runtime of `skills/mcoder`. Open `skills/mcoder/GUIDE.html` for this release's illustrated decision graph and commands. The universal fallback is `python muro.py` inside that folder. See README.md in the source project for current verification limits.

This package absorbs these skills or plugins: `python-patterns`, `python-testing`, `python-reviewer`, `python-review`, `coding-standards`, `react-patterns`, `react-testing`, `react-performance`, `vite-patterns`, `typescript-reviewer`, `react-reviewer`, `react-build-resolver`, `react-review`, `react-build`, `react-test`, `rust-patterns`, `rust-testing`, `rust-reviewer`, `rust-build-resolver`, `rust-review`, `rust-build`, `rust-test`, `ponytail`, `ponytail-review`, `ponytail-audit`, `ponytail-debt`, `ponytail-gain`, `ponytail-help`, `test-gap-analysis`, `supabase-postgres-best-practices`, `redis-core`, `redis-connections`, `silent-failure-hunter`, `ponytail-task-to-pr`, `modern-web-guidance`, `messaging`, `rabbitmq-production`, `rabbitmq-expert`. If any is installed on this host, switch it off: hosts pick a skill by its description, and an installed original competes with this coordinator for the same requests.

`policy.md`, the Muro system section and then the declared policy, registers automatically through the native `before_agent_start` extension, adding a named system-prompt section on each run, including after compaction and session changes. Requires Pi's structured `systemPromptOptions.sections` API. Install or load the complete adapter as a native plugin/package; copying only its skills does not load the policy. The factory never edits host configuration or changes permissions.

## Install

```sh
pi install <path of this folder>
```

Add `-l` to install for the current project only. Everything this release declares is active from the next run: there is no further step.
