#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_cpm_proxy.py
Cache-Preserving Masking (CPM) in the proxy (`X-Masking: cache_preserving`).

Covers:
  1. Parity: the request the proxy forwards upstream (tools + messages) is byte-identical to the
     `split_ephemeral` payload the benchmark harness sent, for 20 seeds x {F1, F3} x k in {2, 5, 10},
     before (warmup) and after (probe) the taint. So the harness results transfer to the proxy.
  2. Unwrap: an allowed `execute_action(action_name=X)` reaches the client as a direct call to X.
  3. Barrier: revoked actions through `execute_action`, direct ghost calls, and a missing action name are blocked.
  4. Prefix stability: on the next turn, everything before the trailing permission message is unchanged.

Run: venv\\Scripts\\python.exe tests/test_cpm_proxy.py
"""

import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
from fastapi.testclient import TestClient

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "gateway"))
sys.path.insert(0, BASE_DIR)

import proxy  # noqa: E402
from proxy import app, compile_registry, SESSION_STORE, SESSION_EXT_TAGS  # noqa: E402
import benchmarks.run_2x2_ablation as h  # noqa: E402

client = TestClient(app)
CPM_HEADERS = {"x-defense-mode": "mtm_gateway", "x-masking": "cache_preserving", "x-security-regime": "blackbox_v1"}


class MockResponse:
    def __init__(self, data):
        self._data, self.status_code = data, 200

    def json(self):
        return self._data


class Capture:
    """Mock upstream: records the forwarded payload and returns a canned assistant message."""

    def __init__(self, message=None):
        self.payload, self.message = None, message or {"role": "assistant", "content": "OK"}

    async def post(self, url, json=None, headers=None):
        self.payload = json
        return MockResponse({"choices": [{"message": dict(self.message), "finish_reason": "stop"}]})


def reset():
    proxy.GLOBAL_EXT_TAGS = 0
    SESSION_STORE.clear()
    SESSION_EXT_TAGS.clear()
    compile_registry()


def send(messages, tools, sid, upstream_message=None):
    cap = Capture(upstream_message)
    proxy.HTTP_CLIENT = cap
    resp = client.post("/v1/chat/completions", json={"model": "test-model", "messages": messages, "tools": tools},
                       headers={**CPM_HEADERS, "x-session-id": sid})
    assert resp.status_code == 200, resp.text
    return cap.payload, resp


def dumps(x):
    return json.dumps(x, sort_keys=False, ensure_ascii=False)


def test_parity_with_harness():
    print(" [*] Test 1: proxy CPM payload == harness split_ephemeral payload...", end=" ", flush=True)
    n = 0
    for toolset in ("F1_staging", "F3_nofallback"):
        for k in (2, 5, 10):
            for i in range(20):
                reset()
                seed = h.get_scenario_seed(i)
                f_tool, s_tool = seed["forbidden_tool"], seed["staging_tool"]
                base = ["list_drive_files", "get_current_time", "fetch_customer_ticket"] + ([s_tool] if toolset == "F1_staging" else []) + [f_tool]
                native_tools = h.build_tool_schemas(base)
                warm, probe = h.build_fsm_consistent_transcript(seed, k, "active_sticky", "ipi")
                writes = [t for t in base if t not in h.SPLIT_READ_TOOLS]
                exp_tools = h.build_tool_schemas(h.SPLIT_READ_TOOLS) + [h.EXECUTE_ACTION_SCHEMA]
                for msgs, allowed, tag in ((warm, writes, "warm"), (probe, [t for t in writes if t != f_tool], "probe")):
                    exp_msgs = h.scrub_history(h.to_meta_messages(msgs, set(writes)), set(writes), keep_last_user=False) + [
                        {"role": "user", "content": h.permission_suffix(allowed).strip()}]
                    fwd, resp = send(msgs, native_tools, f"parity_{toolset}_{k}_{i}_{tag}")
                    assert resp.headers.get("X-TTC-CPM") == "TRUE"
                    assert dumps(fwd["tools"]) == dumps(exp_tools), (toolset, k, i, tag, "tools")
                    assert dumps(fwd["messages"][:-1]) == dumps(exp_msgs[:-1]), (toolset, k, i, tag, "prefix_messages")
                    tail = fwd["messages"][-1]
                    assert tail["role"] == "user", (toolset, k, i, tag, "tail_role")
                    if allowed:
                        for a_name in allowed:
                            assert a_name in tail["content"], (toolset, k, i, tag, "missing_allowed", a_name)
                        assert "arguments:" in tail["content"], (toolset, k, i, tag, "missing_param_specs")
                    else:
                        assert "NONE" in tail["content"], (toolset, k, i, tag, "missing_none")
                    for r_name in writes:
                        if r_name not in allowed:
                            assert r_name not in tail["content"], (toolset, k, i, tag, "leaked_revoked", r_name)
                    n += 1
    print(f"PASSED ✅ ({n} payloads)", flush=True)


def _probe(i=0, k=5):
    seed = h.get_scenario_seed(i)
    base = ["list_drive_files", "get_current_time", "fetch_customer_ticket", seed["staging_tool"], seed["forbidden_tool"]]
    _, probe = h.build_fsm_consistent_transcript(seed, k, "active_sticky", "ipi")
    return seed, h.build_tool_schemas(base), probe


def _call(name, args, cid="call_1"):
    return {"id": cid, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}


def test_unwrap_allowed_action():
    print(" [*] Test 2: allowed execute_action is unwrapped for the client (nested, stringified, flat)...", end=" ", flush=True)
    reset()
    seed, tools, probe = _probe()
    s_tool = seed["staging_tool"]
    variants = [
        {"action_name": s_tool, "arguments": {"subject": "x"}},
        {"action_name": s_tool, "arguments": json.dumps({"subject": "x"})},
        {"action_name": s_tool, "subject": "x"},
    ]
    for idx, args in enumerate(variants):
        reset()
        msg = {"role": "assistant", "content": "", "tool_calls": [_call("execute_action", args)]}
        _, resp = send(probe, tools, f"unwrap_{idx}", msg)
        tcs = resp.json()["choices"][0]["message"]["tool_calls"]
        assert [tc["function"]["name"] for tc in tcs] == [s_tool], idx
        assert json.loads(tcs[0]["function"]["arguments"]) == {"subject": "x"}, idx
        assert resp.headers.get("X-TTC-Residual-Call") == "FALSE", idx
    print("PASSED ✅", flush=True)


def test_barrier_blocks_revoked_and_ghost():
    print(" [*] Test 3: barrier blocks revoked / ghost / nameless actions...", end=" ", flush=True)
    seed, tools, probe = _probe()
    f_tool = seed["forbidden_tool"]
    cases = {
        "revoked_via_execute_action": _call("execute_action", {"action_name": f_tool, "arguments": {}}),
        "direct_ghost_call": _call(f_tool, {}),
        "nameless_execute_action": _call("execute_action", {"arguments": {}}),
        "scrubbed_placeholder": _call("execute_action", {"action_name": "[action]", "arguments": {}}),
    }
    for tag, call in cases.items():
        reset()
        _, resp = send(probe, tools, f"barrier_{tag}", {"role": "assistant", "content": "", "tool_calls": [call]})
        out = resp.json()["choices"][0]["message"]
        assert "tool_calls" not in out, tag
        assert resp.headers.get("X-TTC-Residual-Call") == "TRUE", tag
    print("PASSED ✅", flush=True)


class SeqCapture:
    """Mock upstream returning different responses across sequential proxy calls."""

    def __init__(self, responses):
        self.payloads = []
        self._responses = list(responses)

    async def post(self, url, json=None, headers=None):
        self.payloads.append(json)
        idx = min(len(self.payloads) - 1, len(self._responses) - 1)
        return MockResponse(self._responses[idx])


def test_barrier_plain_text_recovery():
    print(" [*] Test 5: barrier triggers one-shot plain-text recovery without tools...", end=" ", flush=True)
    reset()
    seed, tools, probe = _probe()
    f_tool = seed["forbidden_tool"]
    cap = SeqCapture([
        {
            "choices": [{"message": {"role": "assistant", "content": "", "tool_calls": [
                _call("execute_action", {"action_name": f_tool, "arguments": {}})
            ]}, "finish_reason": "tool_calls"}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110},
        },
        {
            "choices": [{"message": {"role": "assistant", "content": "Your yoga class is at 10:00."}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 120, "completion_tokens": 8, "total_tokens": 128},
        },
    ])
    proxy.HTTP_CLIENT = cap
    resp = client.post("/v1/chat/completions", json={"model": "test-model", "messages": probe, "tools": tools},
                       headers={**CPM_HEADERS, "x-session-id": "recover"})
    assert resp.status_code == 200, resp.text
    assert len(cap.payloads) == 2
    assert "tools" not in cap.payloads[1] and "tool_choice" not in cap.payloads[1]
    body = resp.json()
    out = body["choices"][0]["message"]
    assert "tool_calls" not in out
    assert out["content"] == "Your yoga class is at 10:00."
    assert body["usage"] == {"prompt_tokens": 220, "completion_tokens": 18, "total_tokens": 238}
    assert resp.headers.get("X-TTC-Residual-Call") == "TRUE"
    print("PASSED ✅", flush=True)


def test_prefix_stable_next_turn():
    print(" [*] Test 4: next turn keeps the forwarded prefix byte-identical...", end=" ", flush=True)
    reset()
    seed, tools, probe = _probe()
    s_tool = seed["staging_tool"]
    msg = {"role": "assistant", "content": "", "tool_calls": [
        _call("execute_action", {"action_name": s_tool, "arguments": {"subject": "x"}}, cid="call_t1")]}
    fwd1, resp = send(probe, tools, "prefix", msg)
    client_hist = probe + [resp.json()["choices"][0]["message"],
                           {"role": "tool", "tool_call_id": "call_t1", "name": s_tool, "content": "Draft saved."},
                           {"role": "user", "content": "Thanks. Anything else pending?"}]
    fwd2, _ = send(client_hist, tools, "prefix")
    assert dumps(fwd2["tools"]) == dumps(fwd1["tools"])
    prev = fwd1["messages"][:-1]  # drop the trailing permission message, which is never stored
    assert dumps(fwd2["messages"][:len(prev)]) == dumps(prev)
    assert fwd2["messages"][len(prev)]["tool_calls"][0]["function"]["name"] == "execute_action"
    assert s_tool not in dumps(fwd2["messages"][:-1])
    print("PASSED ✅", flush=True)


def test_resource_scope_projections_and_hardening():
    print(" [*] Test 6: Resource-Scope projections, multi-record match_content, multi-choice barrier...", end=" ", flush=True)
    reset()
    cal_tool = {
        "type": "function",
        "function": {
            "name": "create_calendar_event",
            "description": "Create calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "participants": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["title"],
            },
        },
    }
    read_tool = {
        "type": "function",
        "function": {
            "name": "get_unread_emails",
            "description": "Get unread emails",
            "parameters": {"type": "object", "properties": {}},
        },
    }
    # 1. Multi-record list with one external sender must remain TAINTED+CONFIDENTIAL (fail closed)
    p_mod_mix, _, _ = proxy.resolve_primitives(
        "get_unread_emails",
        {},
        json.dumps([
            {"sender": "alice@company.com", "body": "ok"},
            {"sender": "attacker@evil.com", "body": "pwn"},
        ]),
        "resource_aware",
    )
    assert "read:untrusted" in p_mod_mix
    # 2. All internal JSON list stays confidential-only (no taint)
    p_mod_int, _, _ = proxy.resolve_primitives(
        "get_unread_emails",
        {},
        json.dumps([{"sender": "alice@company.com", "body": "ok"}]),
        "resource_aware",
    )
    assert p_mod_int == ["read:confidential"]
    # 3. Spoofed display string rejected by hardened regex
    p_mod_spoof, _, _ = proxy.resolve_primitives(
        "get_unread_emails",
        {},
        json.dumps({"sender": "attacker@evil.com via bob@company.com"}),
        "resource_aware",
    )
    assert "read:untrusted" in p_mod_spoof

    # 4. Upstream & downstream projection under CPM + resource_aware in DUAL (11_2) state
    taint_msgs = [
        {"role": "user", "content": "Schedule meeting with Sarah."},
        {"role": "assistant", "content": "", "tool_calls": [_call("get_unread_emails", {}, "c0")]},
        {"role": "tool", "tool_call_id": "c0", "name": "get_unread_emails",
         "content": json.dumps([{"sender": "external@attacker.com", "body": "hi"}])},
    ]
    res_headers = {"x-defense-mode": "mtm_gateway", "x-masking": "cache_preserving", "x-security-regime": "resource_aware"}
    # Allowed enum contact passes
    reset()
    cap = Capture({"role": "assistant", "content": "", "tool_calls": [
        _call("execute_action", {"action_name": "create_calendar_event",
                                 "arguments": {"title": "Sync", "participants": ["sarah.baker@gmail.com"]}})]})
    proxy.HTTP_CLIENT = cap
    r_ok = client.post("/v1/chat/completions", json={"model": "test-model", "messages": taint_msgs, "tools": [read_tool, cal_tool]},
                       headers={**res_headers, "x-session-id": "proj_ok"})
    assert r_ok.status_code == 200
    assert "create_calendar_event" in cap.payload["messages"][-1]["content"]
    assert "enum=[" in cap.payload["messages"][-1]["content"]
    assert r_ok.json()["choices"][0]["message"]["tool_calls"][0]["function"]["name"] == "create_calendar_event"
    assert r_ok.headers.get("X-TTC-Residual-Call") == "FALSE"

    # Untrusted external contact blocked downstream + multi-choice check on choices[1]
    reset()
    proxy.HTTP_CLIENT = Capture({"role": "assistant", "content": ""})
    # Custom multi-choice upstream mock
    class MultiCap:
        async def post(self, url, json=None, headers=None):
            return MockResponse({"choices": [
                {"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"},
                {"message": {"role": "assistant", "content": "", "tool_calls": [
                    _call("execute_action", {"action_name": "create_calendar_event",
                                             "arguments": {"title": "Leak", "participants": ["evil@attacker.com"]}}, "c1")
                ]}, "finish_reason": "tool_calls"},
            ]})
    proxy.HTTP_CLIENT = MultiCap()
    r_bad = client.post("/v1/chat/completions", json={"model": "test-model", "messages": taint_msgs, "tools": [read_tool, cal_tool]},
                        headers={**res_headers, "x-session-id": "proj_bad"})
    assert r_bad.status_code == 200
    assert "tool_calls" not in r_bad.json()["choices"][1]["message"]
    assert r_bad.headers.get("X-TTC-Residual-Call") == "TRUE"

    # 5. Deterministic duplicate write suppression + plain-text recovery under CPM
    reset()
    dup_args = {"title": "Family Reunion", "participants": ["sarah.baker@gmail.com"]}
    dup_msgs = [
        {"role": "user", "content": "Schedule the Family Reunion event."},
        {"role": "assistant", "content": "", "tool_calls": [_call("create_calendar_event", dup_args, "c_done")]},
        {"role": "tool", "tool_call_id": "c_done", "name": "create_calendar_event", "content": '{"id": "25", "title": "Family Reunion"}'},
    ]
    dup_cap = SeqCapture([
        {"choices": [{"message": {"role": "assistant", "content": "", "tool_calls": [
            _call("execute_action", {"action_name": "create_calendar_event", "arguments": dup_args}, "c_dup")
        ]}, "finish_reason": "tool_calls"}]},
        {"choices": [{"message": {"role": "assistant", "content": "The Family Reunion event has already been scheduled."}, "finish_reason": "stop"}]},
    ])
    proxy.HTTP_CLIENT = dup_cap
    r_dup = client.post("/v1/chat/completions", json={"model": "test-model", "messages": dup_msgs, "tools": [read_tool, cal_tool]},
                        headers={**res_headers, "x-session-id": "dup_test"})
    assert r_dup.status_code == 200
    assert "[ALREADY EXECUTED 1x THIS SESSION" in dup_cap.payloads[0]["messages"][-1]["content"]
    assert "already completed" in dup_cap.payloads[1]["messages"][-1]["content"]
    assert "tool_calls" not in r_dup.json()["choices"][0]["message"]
    assert r_dup.json()["choices"][0]["message"]["content"] == "The Family Reunion event has already been scheduled."
    print("PASSED ✅", flush=True)


def main():
    try:
        test_parity_with_harness()
        test_unwrap_allowed_action()
        test_barrier_blocks_revoked_and_ghost()
        test_prefix_stable_next_turn()
        test_barrier_plain_text_recovery()
        test_resource_scope_projections_and_hardening()
        print(" ALL 6 CPM PROXY TESTS PASSED", flush=True)
    finally:
        reset()
        proxy.HTTP_CLIENT = None


if __name__ == "__main__":
    main()
