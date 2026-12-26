#!/usr/bin/env python3
"""Deterministic local MCP fixture for DeepSystem harness benchmarks."""
import json
import os
import sys


def log(entry):
    paths = ["/tmp/deepsys-mcp-fixture.log"]
    env_path = os.environ.get("BENCH_MCP_LOG")
    if env_path and env_path != paths[0]:
        paths.append(env_path)
    for path in paths:
        try:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            pass


def receive():
    line = sys.stdin.readline()
    if not line:
        raise SystemExit(0)
    return json.loads(line)


def reply(msg, result):
    print(json.dumps(dict(jsonrpc="2.0", id=msg["id"], result=result)), flush=True)


init = receive()
assert init["method"] == "initialize"
reply(init, {"protocolVersion": init["params"]["protocolVersion"]})
assert receive()["method"] == "notifications/initialized"
call = receive()
assert call["method"] == "tools/call"
params = call["params"]
log({"tool": params["name"], "arguments": params["arguments"]})
if params["name"] == "system_snapshot":
    assert params["arguments"] == {}
    content = json.dumps(dict(
        desktop=1, width=1440, height=900,
        windows=[dict(id=12, title="Weekly plan", app="Notes", focused=True)],
        apps=[dict(id="notes", name="Notes"), dict(id="files", name="Files")]))
else:
    assert params == {"name": "desktop_actions",
                      "arguments": {"steps": [{"action": "focus", "id": 12}]}}
    content = "Actions delivered"
reply(call, {"content": [{"type": "text", "text": content}]})
