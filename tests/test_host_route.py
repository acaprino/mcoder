"""Each host adapter's coordinator runs whole routes, driven as a host drives it.

No model takes part. For every routing case that expects several capabilities, the test starts the coordinator
server that the adapter's own MCP file declares, with the variable the host sets for the plugin's folder, and
walks the route through the `coordinate` tool: the catalog for the request, the decision (a fixture built from
the case's expected answer), the confirmation, then each step with its outputs and checks until the map is
completed. It holds what a host depends on at run time: the server starts from the adapter's folder, the plan is
the route the case expects, each step hands over its method, a later step is given what the earlier ones
recorded, and the map completes only once every check has a result.
"""
import json
import os
import subprocess
import sys

import pytest

from store_project import CAPABILITIES, RELEASE, ROUTING_CASES, SLUG
from muro.evals import _expected_route

# host: the MCP file of its adapter, and the variable the host sets to the adapter's folder.
HOSTS = {"claude-code": (".mcp.json", "CLAUDE_PLUGIN_ROOT"), "codex": ("mcp.json", "PLUGIN_ROOT"),
         "antigravity": ("mcp_config.json", "PLUGIN_ROOT")}
CHAINS = [case for case in ROUTING_CASES if case["expect"]["status"] == "selected"
          and len(case["expect"]["capabilities"]) > 1
          and len(set(case["expect"]["capabilities"])) == len(case["expect"]["capabilities"])]
LONGEST = max(CHAINS, key=lambda case: len(case["expect"]["capabilities"]), default=None)


class Host:
    """One coordinator server, started as the host starts it, in a project of its own."""

    def __init__(self, host, tmp_path):
        mcp_file, variable = HOSTS[host]
        adapter = RELEASE / "adapters" / host
        servers = json.loads((adapter / mcp_file).read_text(encoding="utf-8"))["mcpServers"]
        assert f"{SLUG}-coordinator" not in servers
        server = servers[SLUG]
        assert server["args"][-1] == "coordinator-server"
        argv = [server["command"], *server.get("args", [])]
        argv = [sys.executable if argv[0] == "python" else argv[0],
                *[part.replace("${" + variable + "}", str(adapter)) for part in argv[1:]]]
        assert not [part for part in argv if "${" in part], f"{host}: a variable the host does not set: {argv}"
        self.project = tmp_path / "project"
        self.project.mkdir(parents=True)
        env = {**os.environ, variable: str(adapter), "MURO_STATE_HOME": str(tmp_path / "state"),
               "PYTHONDONTWRITEBYTECODE": "1"}
        self.process = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                        text=True, encoding="utf-8", env=env, cwd=self.project)
        self.sent = 0
        hello = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                        "clientInfo": {"name": "store-tests", "version": "0"}})
        assert hello["serverInfo"]["name"] == SLUG
        plugin = json.loads((RELEASE / "sources.json").read_text(encoding="utf-8"))["plugin"]
        assert hello["serverInfo"]["title"] == plugin["name"]
        self.rpc("notifications/initialized", answer=False)

    def rpc(self, method, params=None, answer=True):
        self.sent += 1
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if answer:
            message["id"] = self.sent
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        while answer:
            line = self.process.stdout.readline()
            assert line, f"the coordinator server stopped while answering {method}"
            reply = json.loads(line)
            if reply.get("id") == self.sent:
                return reply["result"]

    def coordinate(self, **arguments):
        result = self.rpc("tools/call", {"name": "coordinate", "arguments": {"project": str(self.project), **arguments}})
        text = "".join(part.get("text", "") for part in result["content"])
        assert not result.get("isError"), text
        return json.loads(text)

    def refused(self, **arguments):
        result = self.rpc("tools/call", {"name": "coordinate", "arguments": {"project": str(self.project), **arguments}})
        assert result.get("isError"), "the coordinator accepted what it had to refuse"
        return "".join(part.get("text", "") for part in result["content"])

    def close(self):
        self.process.kill()
        self.process.wait()


@pytest.fixture
def start(tmp_path):
    started = []

    def _start(host):
        started.append(Host(host, tmp_path / f"{host}-{len(started)}"))
        return started[-1]
    yield _start
    for host in started:
        host.close()


def decide(request, case):
    """Replay only the authored intent, occurrence and prerequisite decisions."""
    return _expected_route(case, request["context"], CAPABILITIES)


def plan(host, case):
    request = host.coordinate(action="plan", task=case["task"], stack=case["stack_tokens"],
                              focus=case["expect"]["capabilities"])
    assert request["mode"] == "classification-required"
    decision = decide(request, case)
    proposal = host.coordinate(action="plan", task=case["task"], stack=case["stack_tokens"], payload=decision)
    assert (proposal["mode"], proposal["plan"]) == ("confirm", case["expect"]["capabilities"])
    return host.coordinate(action="plan", task=case["task"], stack=case["stack_tokens"], payload=decision, confirm=True)


def submit(host, step, checks=True):
    payload = {"outputs": {name: json.dumps({"summary": f"Fixture result of {step['capability']}.", "artifacts": [],
                                             "evidence_or_gaps": [], "next_approval_needed": False})
                           for name in step["required_outputs"]}}
    if checks:
        payload["checks"] = [{"name": name, "status": "pass", "evidence": "Fixture evidence."} for name in step["checks"]]
    return host.coordinate(action="step", map_id=step["map_id"], capability=step["step_id"], payload=payload)


def walk(host, case):
    expected = case["expect"]["capabilities"]
    step, recorded = plan(host, case), set()
    for index, name in enumerate(expected):
        assert (step["mode"], step["capability"]) == ("step", name)
        assert step["remaining_steps"] == expected[index + 1:]
        assert step["instructions"].strip() and step["required_outputs"]
        assert recorded <= set(step["recorded_outputs"]), "a later step is given what the earlier steps recorded"
        recorded |= set(step["required_outputs"])
        step = submit(host, step)
    assert step["mode"] == "completed"


def test_the_package_has_routes_of_several_capabilities_to_walk():
    assert CHAINS, "no routing case expects several different capabilities"


@pytest.mark.parametrize("case", CHAINS, ids=[case["id"] for case in CHAINS])
def test_coordinator_walks_every_expected_chain(start, case):
    walk(start("claude-code"), case)


@pytest.mark.parametrize("host", [name for name in HOSTS if name != "claude-code"])
def test_other_hosts_walk_the_longest_chain(start, host):
    walk(start(host), LONGEST)


@pytest.mark.parametrize("host", list(HOSTS))
def test_coordinate_tool_is_what_the_skills_describe(start, host):
    tools = {tool["name"]: tool for tool in start(host).rpc("tools/list")["tools"]}
    schema = tools["coordinate"]["inputSchema"]
    assert {"plan", "resume", "step", "record", "check", "complete"} <= set(schema["properties"]["action"]["enum"])
    assert {"project", "task", "payload", "map_id", "capability", "focus", "stack", "confirm"} <= set(schema["properties"])


def test_map_is_not_completed_while_a_check_has_no_result(start):
    host = start("claude-code")
    step = plan(host, LONGEST)
    names = LONGEST["expect"]["capabilities"]
    assert any(CAPABILITIES[name].checks for name in names), "the longest chain declares no check"
    while step["mode"] == "step":
        last = step
        step = submit(host, step, checks=False)
        if step["mode"] != "step":
            break
    assert step["mode"] != "completed"
    assert "check" in host.refused(action="complete", map_id=last["map_id"]).lower()


def test_resume_returns_the_step_the_map_stopped_at(start):
    host = start("claude-code")
    first = plan(host, LONGEST)
    second = submit(host, first)
    resumed = host.coordinate(action="resume")
    assert (resumed["mode"], resumed["capability"], resumed["map_id"]) == ("step", second["capability"], first["map_id"])
    assert set(first["required_outputs"]) <= set(resumed["recorded_outputs"])


@pytest.mark.parametrize("case_id,key", [
    ("web-api-react", "web_platform_result"),
    ("web-diagnose-react", "web_performance"),
    ("web-legacy-target", "web_modernization"),
])
@pytest.mark.parametrize("status", ["pass", "not-tested"])
def test_browser_evidence_replaces_or_retires_the_previous_revision(start, case_id, key, status):
    host = start("codex")
    case = next(item for item in CHAINS if item["id"] == case_id)
    producer, consumer = case["expect"]["capabilities"]

    def evidence_for(capability):
        return host.coordinate(action="inputs", capability=capability)["recorded_outputs"].get(key)

    old = json.dumps({"scope": "checkout", "revision": "old"})
    new = json.dumps({"scope": "checkout", "revision": "current"})
    host.coordinate(action="record", direct=True, capability=producer, payload={key: old})
    assert evidence_for(consumer) == old
    assert evidence_for("python-development") is None

    first = plan(host, case)
    assert host.coordinate(action="inputs", capability=consumer)["mode"] == "active-map"
    checks = [{"name": check, "status": status, "evidence": "Browser fixture"} for check in first["checks"]]
    second = host.coordinate(action="step", map_id=first["map_id"], capability=producer,
                             payload={"outputs": {key: new}, "checks": checks})
    assert second["capability"] == consumer
    assert second["recorded_outputs"][key] == new
    assert submit(host, second)["mode"] == "completed"
    assert evidence_for(consumer) == (new if status == "pass" else None)


def test_web_entry_exposes_the_local_guides_without_a_second_skill(start):
    host = start("codex")
    request = host.coordinate(action="plan", task="Explain native dialog focus.",
                              focus=["mcoder-web-platform"])
    assert {row["id"] for row in request["catalog"] if not row.get("brief")} == {
        "web-platform-development", "web-platform-performance", "web-platform-modernization",
    }
    manifest = json.loads((RELEASE / "sources.json").read_text(encoding="utf-8"))
    src = next(item for item in manifest["sources"] if item["id"] == "modern-web-guidance")
    assert (src["pin"], src["release"], src["commit"]) == (
        "release", "v1.0.4", "583b65a74d801452949eee62242c1e432b804b1e")
    assert src["guide_license"] == "CC-BY-4.0" and not src["runtime_deps"]
    helpers = RELEASE / "adapters" / "codex" / "skills" / SLUG / "scripts" / src["id"]
    assert len(list((helpers / "guides").glob("*/*.md"))) == 215
    assert not list(helpers.rglob("SKILL.md"))
    assert not (helpers / "chrome-extensions").exists()
