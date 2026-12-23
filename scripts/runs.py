"""List recent Bolna executions: ID, cost, tool calls in order, and optionally the transcript.

Usage: python scripts/runs.py [count] [--transcript]
Keys and phone numbers in +country form are redacted.
"""
import json
import re
import sys
import urllib.request

from envfile import require, tls_context

API = "https://api.bolna.ai"


def redact(text):
    return re.sub(r"mesa-s1-[A-Za-z0-9_-]+|bn-[A-Za-z0-9_-]{8,}|\+\d{10,}", "[redacted]", text)


def get(path, key):
    request = urllib.request.Request(API + path, headers={"Authorization": "Bearer " + key,
                                                          "User-Agent": "runs-script"})
    with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
        return json.load(response)


TOOL_BY_ARGUMENTS = {
    ("phone", "pincode"): "verify_customer",
    ("order_id",): "get_order_status",
    ("issue", "order_id"): "check_warranty",
    ("pincode",): "get_pickup_slots",
    ("issue", "order_id", "pickup_date", "slot"): "book_replacement",
}


def tool_calls(execution_id, key):
    """(name, arguments, response) for each tool call, oldest first, from the execution log."""
    rows = get(f"/executions/{execution_id}/log", key).get("data") or []
    calls = []
    for row in rows:
        if row.get("component") != "function_call":
            continue
        data = str(row.get("data"))
        if row.get("type") == "request":
            try:
                keys = tuple(sorted(json.loads(data)))
            except ValueError:
                keys = ()
            name = ("end_call" if "called_fun" in keys
                    else "raise_ticket" if "reason" in keys else TOOL_BY_ARGUMENTS.get(keys, "?"))
            calls.append([name, data, ""])
        elif calls:
            calls[-1][2] = data
    return calls


def main():
    args = [a for a in sys.argv[1:] if a != "--transcript"]
    count = int(args[0]) if args else 5
    key, agent_id = require("BOLNA_API_KEY"), require("BOLNA_AGENT_ID")
    listing = get(f"/v2/agent/{agent_id}/executions?page_size={count}", key)["data"]
    for item in reversed(listing):
        execution = get("/executions/" + item["id"], key)
        print(f"\n== {execution['id']}  {str(execution.get('created_at'))[11:19]} UTC  "
              f"{execution.get('provider')}  status={execution.get('status')}  "
              f"cost={execution.get('total_cost')}  seconds={execution.get('conversation_duration')}")
        for name, arguments, response in tool_calls(execution["id"], key):
            print(redact(f"   {name} {arguments[:230]}\n      -> {response[:130]}"))
        if "--transcript" in sys.argv:
            print(redact(execution.get("transcript") or ""))


if __name__ == "__main__":
    main()
