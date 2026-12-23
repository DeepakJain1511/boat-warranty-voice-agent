"""Latency and cost for Bolna executions.

Usage: python scripts/call_stats.py <execution_id> [<execution_id> ...]

Prints only latency and cost figures. Raw responses can hold phone numbers, so they are never printed.
"""
import json
import statistics
import sys
import urllib.error
import urllib.request

from envfile import require, tls_context

BASE = "https://api.bolna.ai/executions/"


def fetch(execution_id, key):
    request = urllib.request.Request(BASE + execution_id, headers={
        "Authorization": "Bearer " + key, "User-Agent": "call-stats-script"})
    try:
        with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"{execution_id}: HTTP {error.code}. Check the execution ID and BOLNA_API_KEY.")


def first(turn, *names):
    """First numeric value among the given keys, at any depth of one turn."""
    if isinstance(turn, dict):
        for name in names:
            if isinstance(turn.get(name), (int, float)):
                return turn[name]
        for value in turn.values():
            found = first(value, *names)
            if found is not None:
                return found
    elif isinstance(turn, list):
        for value in turn:
            found = first(value, *names)
            if found is not None:
                return found
    return None


def turns(latency, part):
    block = latency.get(part) or {}
    return block.get("turns") or []


def main(ids):
    key = require("BOLNA_API_KEY")
    estimates, costs, minutes = [], [], []
    for execution_id in ids:
        data = fetch(execution_id, key)
        latency = data.get("latency_data") or {}
        stt, llm, tts = (turns(latency, p) for p in ("transcriber", "llm", "synthesizer"))
        count = min(len(stt), len(llm), len(tts))
        for i in range(count):
            last_stt = stt[i].get("turn_latency") if isinstance(stt[i], dict) else None
            if isinstance(last_stt, list):
                last_stt = last_stt[-1] if last_stt else None
            parts = [
                first(last_stt, "sequence_latency", "latency") if isinstance(last_stt, dict)
                else first(stt[i], "latency", "sequence_latency", "time_to_first_token"),
                first(llm[i], "time_to_first_token", "first_token_latency", "latency"),
                first(tts[i], "time_to_first_token", "time_to_first_audio", "latency"),
            ]
            if all(p is not None for p in parts):
                estimates.append(sum(parts))
        cost = data.get("total_cost")
        duration = data.get("conversation_duration")
        if isinstance(cost, (int, float)):
            costs.append(cost)
        if isinstance(duration, (int, float)):
            minutes.append(duration / 60)
        print(f"\n{execution_id}")
        print(f"  duration_s: {duration}   total_cost: {cost}   turns: stt {len(stt)}, llm {len(llm)}, tts {len(tts)}")
        print(f"  time_to_first_audio: {latency.get('time_to_first_audio')}")
        print(f"  cost_breakdown: {json.dumps(data.get('cost_breakdown'))}")
        for name, block in (("stt", stt), ("llm", llm), ("tts", tts)):
            if block:
                print(f"  first {name} turn keys: {sorted(block[0]) if isinstance(block[0], dict) else type(block[0])}")

    print("\nSUMMARY (cost unit: confirm US cents against Call History)")
    if estimates:
        print(f"  component estimate, ms: median {statistics.median(estimates):.0f}, "
              f"worst {max(estimates):.0f}, turns {len(estimates)}  (leaves out the endpointing wait)")
    else:
        print("  component estimate: not computed. Check the turn keys above.")
    if costs:
        print(f"  cost per call: average {statistics.mean(costs):.2f} over {len(costs)} calls")
    if costs and minutes and len(costs) == len(minutes) and sum(minutes):
        print(f"  cost per minute: {sum(costs) / sum(minutes):.2f}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
