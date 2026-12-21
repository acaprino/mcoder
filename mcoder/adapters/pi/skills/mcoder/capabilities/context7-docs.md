---
id: "context7-docs"
role: "library-documentation"
when: "—"
after: []
reads: []
outputs: ["library_documentation"]
checks: ["documentation_lookup_accounted_for","library_version_reported"]
intents: [{"id":"engineering.library-docs","description":"Look up exact library, framework, SDK or CLI API behavior, versioned examples, configuration or migration details using Context7. Supply verified documentation to a coding step when needed.","excludes":["Coding tasks with no library documentation question or version-sensitive evidence needed.","General web research unrelated to developer docs."]}]
tools: [{"name":"context7","purpose":"Call the official resolve-library-id and query-docs tools when the host already connects them.","required":false},{"name":"shell","purpose":"Run the pinned Context7 CLI on demand when the host has no Context7 MCP tools.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Context7 Documentation

## Behavior

1. Identify the library, requested behavior and version from the user's question or project dependency files. Open the relevant packaged Context7 original for the available transport.
2. If the host connects Context7, use the MCP instructions and resolve-library-id and query-docs tools. Otherwise use the find-docs instructions with npx --yes ctx7@0.13.1 on Node.js 22.13 or later. Resolve the name, choose the official match and query one concept at a time. Follow the CLI source's three-command limit per question. If the user supplies a valid CLI library ID, follow the original exception to resolution.
3. Pass version to query-docs or --tag to the CLI as the source specifies. Keep credentials, personal data and proprietary code out of queries. On quota or tool failure, follow the original error-handling flow, state what came back and use official docs when available. Distinguish the requested version from the version returned or actually verified.
4. Answer the user's documentation question or hand the result to the capability that needs the API contract.

## Output handoff

Record library_documentation as JSON {"library":"","id":null,"requested_version":null,"verified_version":null,"transport":"","evidence":[{"claim":"","source":""}],"limits":[]}.

## Checks

- documentation_lookup_accounted_for — Record the actual Context7 lookup or its failure and the available documentation evidence.
- library_version_reported — Identify the resolved library, the requested version and the version that the evidence supports.

## Sources

- Source: context7 (upstash/context7@87db9cee348f295c711a792586430bc3861e228d, MIT). Open <package_root>/scripts/context7/skills/context7-mcp/SKILL.source.md or <package_root>/scripts/context7/skills/find-docs/SKILL.source.md.
- Changes for coexistence (ADR-0017): MCoder selects tasks that need library evidence. The original MCP plugin's registration is host-owned since Muro's absorbed-server delivery accepts stdio. The CLI uses the published version matching the selected upstream commit instead of fetching a moving latest. No credential or global installation is part of the capability.
