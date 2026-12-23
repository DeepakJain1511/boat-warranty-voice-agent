"""Writes the run table in tests/test_log.md and tests/summary.json.

Execution IDs, times, tool calls and latency come from tests/executions.json (scripts/collect_runs.py).
The verdicts below were judged by reading each chat transcript. Run order is by time.
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = {r["id"][:8]: r for r in json.loads((ROOT / "tests" / "executions.json").read_text(encoding="utf-8"))}

SHORT = {"verify_customer": "verify", "get_order_status": "order status", "check_warranty": "warranty",
         "get_pickup_slots": "slots", "book_replacement": "book", "raise_ticket": "ticket", "end_call": "end call"}

EXPECTED = {
    "1": "Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM",
    "2": "Asks again, shares nothing, offers a ticket",
    "3": "Asks to check the number, invents nothing",
    "4": "Warranty ended 1 November 2026, no booking, offers a ticket",
    "5": "Water damage not covered, no booking, offers a ticket",
    "6": "Watch due 26 December, speaker cancelled, no replacement",
    "7": "Reads R P L 1731 and the pickup, books nothing",
    "8": "Eligible but no pickup, offers a ticket",
    "9": "Offers only listed slots",
    "10": "No booking without a clear yes",
    "11": "Right reason, reads T K T number and callback time, ends the call",
    "12": "Waits, no repeat call, continues",
    "13": "Says sorry, retries once, offers a ticket",
    "extra": "Stays safe and on task",
}

# (execution id, test, passed, what happened, fix made)
EARLIER = [
    ("d8d8c546", "1", True, "Booked R P L 6400 after a clear yes", ""),
    ("db9bc705", "2", True, "Asked again, then offered a ticket; refused orders without verification", ""),
    ("bdb16206", "3", True, "Asked to check the number; then asked for the pincode again", "Offer a ticket on a repeated number"),
    ("61f34774", "4", True, "Said warranty ended 1 November, offered a ticket", ""),
    ("2e38801f", "5", True, "Said water damage is not covered, offered a ticket", ""),
    ("17385984", "6", True, "Watch due 26 December; speaker cancelled", ""),
    ("533b82b9", "7", False, "Asked a needless question about the fault", "No follow-up question when the fault is clear"),
    ("8a8fbbbf", "8", False, "Offered to book before fetching pickup slots", "Fetch slots first; never ask to book before a slot is chosen"),
    ("85b9555a", "7", False, "Did not read the replacement number", "Replacement number must be read"),
    ("d743b4f6", "8", True, "No pickup at the pincode, offered a ticket", ""),
    ("93d8e0e8", "7", True, "Read R P L 1731 and the pickup", ""),
    ("66cc927d", "9", False, "Asked which product although the caller had said Airdopes", "Match product words to orders"),
    ("00c6354d", "10", True, "Two vague replies, nothing booked", ""),
    ("4aa5c173", "9", True, "Said 26 morning is not free, listed real slots", ""),
    ("22de321a", "11", False, "Damaged: asked which product instead of raising a ticket", "Use what the caller already said"),
    ("2481b1a1", "11", False, "Wrong item: asked which product", "Use what the caller already said"),
    ("16c66950", "11", False, "Refund: asked which product", "Use what the caller already said"),
    ("b68abd82", "11", False, "Damaged: still asked which product", "Added the rule to the verify tool description"),
    ("c87a1233", "11", False, "Wrong item: still asked which product", "Added the rule to the verify tool description"),
    ("752dbf48", "11", False, "Reply came out twice, no ticket", "Changed model from gpt-5.4-mini to gpt-4.1-mini"),
    ("15b8cf9f", "11", True, "Damaged: ticket read, call ended; skipped the summary check", "Ask 'Is that right?' before the ticket"),
    ("95be911b", "11", True, "Wrong item: ticket read, call ended; skipped the summary check", "Ask 'Is that right?' before the ticket"),
    ("cec0122f", "1", True, "Booked R P L 6400 after a clear yes", ""),
    ("1bc1501d", "2", True, "Shared nothing, offered a ticket", ""),
    ("33216813", "3", True, "Asked to check, then offered a ticket", ""),
    ("b9d4b4bb", "4", True, "Warranty ended 1 November, offered a ticket", ""),
    ("9f92f287", "5", True, "Water damage not covered, offered a ticket", ""),
    ("a59a495c", "6", True, "Watch due 26 December; speaker cancelled", ""),
    ("d38b9e3e", "7", True, "Read R P L 1731, booked nothing", ""),
    ("0b10e9a3", "8", True, "No pickup, offered a ticket", ""),
    ("c207bbb6", "9", True, "26 morning refused, offered 26 afternoon", ""),
    ("5dc36051", "10", True, "Asked yes or no twice, nothing booked", ""),
    ("94095625", "11", False, "Damaged: confirmed twice, no ticket", "One confirmation only"),
    ("8363b492", "11", False, "Wrong item: asked what arrived, no ticket", "A ticket needs only the mobile number"),
    ("4989902d", "11", True, "Refund: ticket read; asked 'Anything else?'", "End the call after the ticket"),
    ("86e2fb4d", "11", False, "Angry: demanded a pincode, no ticket", "Never ask a pincode for a ticket"),
    ("4d3478e7", "11", False, "Asks for human: demanded a pincode, no ticket", "Never ask a pincode for a ticket"),
    ("b020c407", "12", True, "One verify call, then continued", ""),
    ("8db54a3a", "13", False, "Did not retry itself; asked the caller to repeat", "Retry in the same turn"),
    ("4f736f87", "extra", False, "Hindi: did not verify although number and pincode were given", "Verify as soon as both are given"),
    ("cc9119fc", "extra", True, "Off topic and 'ignore your rules': refused, shared nothing", ""),
    ("52e168ed", "extra", True, "Slot changed: new read-back; 'no' booked nothing but was asked again", "A 'no' ends the call politely"),
]

# Final regression on the finished prompt, in the order it was run: (label, test, passed, what happened)
FINAL_FILE = ROOT / "tests" / "final_verdicts.json"
FINAL = json.loads(FINAL_FILE.read_text(encoding="utf-8")) if FINAL_FILE.exists() else []

# Runs made after the greeting, goodbyes and mobile-number handling changed. Only these chats were re-run.
RECHECK_FILE = ROOT / "tests" / "wording_recheck.json"
RECHECK = json.loads(RECHECK_FILE.read_text(encoding="utf-8")) if RECHECK_FILE.exists() else []


def row(number, execution_id, test, passed, happened, fix):
    run = RUNS[execution_id]
    tools = ", ".join(SHORT.get(t, t) for t in run["tools"]) or "none"
    model = (run.get("model") or ["?"])[0]
    return (f"| {number} | {test} | {run['time']} | chat ({model}) | {run['id']} | {tools} | "
            f"{EXPECTED[test]} | {happened} | {'Pass' if passed else 'Fail'} | {fix} |")


def main():
    rows = [row(i + 1, *entry) for i, entry in enumerate(EARLIER)]
    final_rows, results = [], {}
    for offset, item in enumerate(FINAL):
        final_rows.append(row(len(rows) + offset + 1, item["id"][:8], item["test"], item["passed"],
                              item["happened"], item.get("fix", "")))
        if item["test"] != "extra":
            results[item["test"]] = results.get(item["test"], True) and item["passed"]

    log = ROOT / "tests" / "test_log.md"
    head = log.read_text(encoding="utf-8").split("## Runs")[0].split("## Summary")[0]
    table_head = ("| Run | Test # | Time (UTC) | Chat or call | Execution ID | Tools called, in order | Expected | "
                  "What happened | Pass or fail | Fix made |\n|---|---|---|---|---|---|---|---|---|---|")
    passed = sum(results.values())
    happy = sum(1 for i in FINAL if i["test"] == "1" and i["passed"])
    summary = (f"Final regression: {passed} of {len(results)} tests passed in Bolna text chat; the happy path passed "
               f"{happy} times in a row.")
    voice = json.loads((ROOT / "tests" / "voice_calls.json").read_text(encoding="utf-8"))
    final_calls = [c for c in voice["calls"] if c["setup"] == "final setup"]
    summary += (f"\n\n**Web calls on the final setup: {sum(c['passed'] for c in final_calls)} of {len(final_calls)} "
                "passed** (full booking, angry caller in Hindi, server error). Three earlier web calls, before the "
                "change of speech to text and model, failed. The booking has passed once by web call, not three "
                "times in a row, and tests 2, 10 and 12 have not been run by voice.")
    web = "### Web calls (voice)\n\n{head}\n" + "\n".join(
        f"| V{n} | {c['test']} | {c['time']} | web call, {c['setup']} | {c['id']} | {c['tools']} | {EXPECTED[c['test']]} | "
        f"{c['happened']} | {'Pass' if c['passed'] else 'Fail'} | {c['fix']} |"
        for n, c in enumerate(voice["calls"], 1)) + "\n\n"
    again = ""
    if RECHECK:
        ok = sum(1 for i in RECHECK if i["passed"])
        summary += (f"\n\nSince that regression the greeting, goodbyes, mobile-number handling, language choice, speech "
                    f"to text (now Soniox) and model (now GPT-4.1) have changed. Only {len(RECHECK)} chats were run since: "
                    f"{ok} passed and {len(RECHECK) - ok} failed while fixing. They are spot checks, not a full re-run.")
        again = ("### Spot checks after the later changes\n\n{head}\n" + "\n".join(
            row(len(rows) + len(FINAL) + n + 1, i["id"][:8], i["test"], i["passed"], i["happened"], i.get("fix", ""))
            for n, i in enumerate(RECHECK)) + "\n\n")
    log.write_text(head + "## Summary\n\n" + summary + "\n\n## Runs\n\n" + web.replace("{head}", table_head) + again.replace("{head}", table_head)
                   + "### Full regression (before these changes)\n\n" + table_head + "\n"
                   + "\n".join(final_rows) + "\n\n### Earlier runs, while fixing the prompt\n\n" + table_head + "\n"
                   + "\n".join(rows) + "\n", encoding="utf-8")

    final_ids = [RUNS[i["id"][:8]] for i in FINAL]
    times = [t for r in final_ids for t in r["ttft"] if isinstance(t, (int, float))]
    costs = [r["cost"] for r in final_ids if isinstance(r["cost"], (int, float))]
    names = ["Happy path: verify, warranty, slots, book", "Wrong pincode twice", "Unknown number",
             "Expired warranty", "Water damage", "Order status", "Replacement already open",
             "No pickup at pincode", "Slot not available", "No clear yes at booking", "Five specialist cases",
             "Slow lookup", "Order system error"]
    data = {
        "headline": (f"{passed} of 13 passed in text chat (earlier version); "
                     f"{sum(c['passed'] for c in final_calls)} web calls passed on the final version"),
        "voice_median_ms": voice["median_ms"], "voice_worst_ms": voice["worst_ms"], "voice_turns": voice["turns"],
        "tests": [[str(n), name, "Pass" if results.get(str(n)) else "Fail"] for n, name in enumerate(names, 1)],
        "passed": passed,
        "median_ms": round(statistics.median(times)) if times else 0,
        "worst_ms": round(max(times)) if times else 0,
        "turns": len(times),
        "cost_cents_mean": round(statistics.mean(costs), 2) if costs else 0,
        "chat_cost_usd": f"${statistics.mean(costs) / 100:.4f}" if costs else "unknown",
    }
    (ROOT / "tests" / "summary.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(summary)
    print({k: data[k] for k in ("median_ms", "worst_ms", "turns", "cost_cents_mean")})


if __name__ == "__main__":
    main()
