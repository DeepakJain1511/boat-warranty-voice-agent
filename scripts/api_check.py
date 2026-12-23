"""Run the 20 API checks in BUILD.md section 4 and print pass or fail. Never prints the key.

Note: checks 16 to 20 create a replacement and tickets in the class sandbox.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from envfile import ROOT, require, tls_context

BASE = "https://api-production-ace1b4c4.up.railway.app/v1"
KEY = require("MESA_API_KEY")
RESULTS = []


def call(method, path, params):
    url = BASE + path
    headers = {"Authorization": "Bearer " + KEY}
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = json.dumps(params).encode()
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    except Exception as error:  # network problem
        status, raw = 0, json.dumps({"error": type(error).__name__}).encode()
    seconds = time.time() - started
    try:
        body = json.loads(raw)
    except ValueError:
        body = {"raw": raw.decode("utf-8", "replace")[:200]}
    if status == 401:
        sys.exit("401 UNAUTHORIZED: the MESA_API_KEY in .env is wrong. Stopped.")
    if status == 503 and body.get("error") == "PACK_NOT_RELEASED":
        sys.exit("503 PACK_NOT_RELEASED: ask the instructor to open the boAt pack. Stopped.")
    return status, body, seconds


def check(number, label, method, path, params, test):
    status, body, seconds = call(method, path, params)
    try:
        passed = bool(test(status, body, seconds))
    except (KeyError, TypeError, IndexError):
        passed = False
    RESULTS.append({"check": number, "label": label, "status": status,
                    "seconds": round(seconds, 2), "passed": passed, "body": body})
    print(f"{str(number):>4}  {'PASS' if passed else 'FAIL'}  HTTP {status}  {seconds:5.2f}s  {label}")
    if not passed:
        print("        got:", json.dumps(body, ensure_ascii=False)[:400])
    return status, body


def main():
    customers, orders, warranty = "/d2c/customers", "/d2c/orders", "/d2c/warranty"
    slots, book, tickets = "/d2c/pickup-slots", "/d2c/replacements", "/d2c/tickets"

    check(1, "verified customer, 2 orders", "GET", customers, {"phone": "9200000301", "pincode": "560102"},
          lambda s, b, t: s == 200 and b["verified"] is True and b["name"] == "Aditi Menon" and len(b["orders"]) == 2)
    check(2, "wrong pincode", "GET", customers, {"phone": "9200000301", "pincode": "110001"},
          lambda s, b, t: s == 200 and b["verified"] is False)
    check(3, "unknown phone", "GET", customers, {"phone": "9200000404", "pincode": "560102"},
          lambda s, b, t: s == 404 and b["error"] == "CUSTOMER_NOT_FOUND")
    check(4, "server error phone", "GET", customers, {"phone": "9200000500", "pincode": "560102"},
          lambda s, b, t: s == 500 and b["error"] == "UPSTREAM_ERROR")
    check(5, "slow phone", "GET", customers, {"phone": "9200000450", "pincode": "560001"},
          lambda s, b, t: s == 200 and t > 3)
    check("6a", "order in transit", "GET", orders, {"order_id": "BOAT-482304"},
          lambda s, b, t: s == 200 and b["status"] == "in_transit")
    check("6b", "order cancelled", "GET", orders, {"order_id": "BOAT-482307"},
          lambda s, b, t: s == 200 and b["status"] == "cancelled")
    check(7, "order not found", "GET", orders, {"order_id": "BOAT-999999"},
          lambda s, b, t: s == 404 and b["error"] == "ORDER_NOT_FOUND")
    check(8, "eligible", "GET", warranty, {"order_id": "BOAT-482301", "issue": "no_sound"},
          lambda s, b, t: s == 200 and b["eligible"] is True)
    check(9, "warranty expired", "GET", warranty, {"order_id": "BOAT-482302", "issue": "not_charging"},
          lambda s, b, t: s == 200 and b["eligible"] is False and b["reason"] == "warranty_expired")
    check(10, "not covered", "GET", warranty, {"order_id": "BOAT-482303", "issue": "water_damage"},
          lambda s, b, t: s == 200 and b["eligible"] is False and b["reason"] == "not_covered")
    check(11, "replacement exists", "GET", warranty, {"order_id": "BOAT-482305", "issue": "no_sound"},
          lambda s, b, t: s == 409 and b["error"] == "REPLACEMENT_EXISTS" and "RPL-1731" in json.dumps(b))
    check(12, "bad issue value", "GET", warranty, {"order_id": "BOAT-482301", "issue": "broken"},
          lambda s, b, t: s == 422 and b["error"] == "BAD_REQUEST" and b["field"] == "issue")
    check(13, "6 slots, 26 Dec afternoon only", "GET", slots, {"pincode": "560102"},
          lambda s, b, t: s == 200 and len(b["slots"]) == 6
          and [x["slot"] for x in b["slots"] if x["date"] == "2026-12-26"] == ["afternoon"])
    check(14, "no pickup at pincode", "GET", slots, {"pincode": "799001"},
          lambda s, b, t: s == 200 and b["serviceable"] is False and not b["slots"])
    booking = {"order_id": "BOAT-482301", "issue": "no_sound"}
    check(15, "slot not available", "POST", book, dict(booking, pickup_date="2026-12-26", slot="morning"),
          lambda s, b, t: s == 409 and b["error"] == "SLOT_NOT_AVAILABLE")
    check(16, "booking succeeds", "POST", book, dict(booking, pickup_date="2026-12-24", slot="morning"),
          lambda s, b, t: s == 200 and b["created"] is True and b["replacement_id"] == "RPL-6400"
          and b["pickup_window"] == "10 AM to 1 PM")

    # 17: does the first booking block a second one?
    check("17a", "warranty still eligible after booking", "GET", warranty, booking,
          lambda s, b, t: s == 200 and b["eligible"] is True)
    check("17b", "same booking works again", "POST", book, dict(booking, pickup_date="2026-12-24", slot="morning"),
          lambda s, b, t: s == 200 and b["created"] is True)

    ticket = {"phone": "9200000302", "reason": "angry_customer",
              "summary": "API check: caller upset that water damage is not covered.", "order_id": "BOAT-482303"}
    ticket_ok = lambda s, b, t: s == 200 and b["ticket_id"].startswith("TKT-")
    check(18, "P1 ticket within 4 hours", "POST", tickets, ticket,
          lambda s, b, t: ticket_ok(s, b, t) and b["priority"] == "P1" and b["callback"] == "within 4 hours")
    _, empty = check(19, "ticket with empty order_id", "POST", tickets, dict(ticket, reason="other", order_id=""), ticket_ok)
    _, failing = check(20, "ticket for server-error phone", "POST", tickets,
                       {"phone": "9200000500", "reason": "other", "summary": "API check: verification failed."}, ticket_ok)

    print("\ncallback for empty order_id:", empty.get("callback", "none"))
    print("callback for server-error phone:", failing.get("callback", "none"))
    print(f"{sum(r['passed'] for r in RESULTS)} of {len(RESULTS)} checks passed")
    out = ROOT / "tests" / "api_check_results.json"
    out.write_text(json.dumps({"run_at": time.strftime("%Y-%m-%d %H:%M:%S %z"), "results": RESULTS},
                              indent=2, ensure_ascii=False), encoding="utf-8")
    print("saved tests/api_check_results.json")


if __name__ == "__main__":
    main()
