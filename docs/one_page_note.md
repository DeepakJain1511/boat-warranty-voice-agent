# One-page note: latency, cost and business case

## Latency per reply

| Measure | Value | Turns | Method |
|---|---|---|---|
| Median, voice | Not measured | 0 | Gap timed on a recording; needs spoken web calls |
| Worst, voice | Not measured | 0 | Same |
| Median, model only | 471 ms | 103 | Model time to first token in Bolna text chat, final regression |
| Worst, model only | 1211 ms | 103 | Same |

The model-only figures leave out speech to text, voice synthesis, tool calls and the pause the agent waits before replying (700 ms endpointing plus 900 ms linear delay, raised so callers are not cut off while reading a number), so a spoken reply will be slower.

## Cost per call

- **Measured:** $0.0041 of model cost per text test chat (average Bolna `total_cost`, final regression).
- **Estimate for a voice call:** about $0.18 (about ₹17) for a 3-minute call, from the $0.06 a minute Bolna shows on the agent page. No voice call has been billed yet, and the 3-minute length is an assumption.

## Business case

| Input | Value | Basis |
|---|---|---|
| boAt units sold in India, FY25 | over 34 million | [Business Today, citing the updated DRHP](https://www.businesstoday.in/amp/markets/ipo-corner/story/boat-parent-imagine-marketing-files-updated-drhp-for-rs-1500-crore-ipo-check-details-500014-2025-10-29) |
| Warranty calls per month | about 57,000 | **Estimate**: 34 million units x 2% that call about a fault in a year, divided by 12. The 2% is our assumption; boAt's call volume is not public. |
| Human agent cost per hour, voice, India | ₹500 to ₹1,175 | [MyOperator, 2026 pricing guide](https://myoperator.com/blog/ai-support-agent-vs-call-center-india-cost-2026) (a vendor source) |
| Calls handled per agent hour | 10 | **Estimate**: about 6 minutes per call with wrap-up |
| Human cost per call | about ₹80 (range ₹50 to ₹118) | Hourly rate divided by 10; ₹80 is a rounded middle value |
| Share resolved without a human | 70% | **Estimate**; the pilot measures it |
| Agent cost per call | about ₹17 | **Estimate**: 3 minutes x $0.06, at ₹92.5 a dollar ([Trading Economics](https://tradingeconomics.com/india/currency), 22 December 2026) |
| Setup cost | about ₹3 lakh | **Estimate**: integration with the order system and testing |

Formulas (the agent takes every call, and people still handle the calls it does not resolve):

- Monthly saving = calls x human cost - calls x agent cost - calls not resolved x human cost
- Payback in months = setup cost / monthly saving

Monthly saving: 57,000 x ₹80 - 57,000 x ₹17 - 17,100 x ₹80 = **about ₹22 lakh** (estimate). Payback: **under 1 month** (estimate).

At the range ends for human cost (₹50 and ₹118 a call), the monthly saving is about ₹10 lakh and ₹37 lakh.

## Pilot

4 weeks on warranty calls. Go ahead if at least 70% (**estimate**) of eligible calls end in a booking without a human, with zero wrong bookings.
