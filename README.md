# boAt warranty replacement voice agent (Bolna)

An inbound voice agent for boAt support. It verifies the caller, checks the warranty and books a free replacement pickup. If it cannot, it raises a ticket and a specialist calls the caller back.

A call is **done** when the caller has a replacement number and a pickup slot, or a ticket number and a callback time.

> Student project for Mesa School of Business. Mock API and mock data. Not affiliated with or endorsed by boAt.

## Links

| What | Link |
|---|---|
| Web call (no login) | https://boat-warranty-agent.vercel.app |
| Code | https://github.com/DeepakJain1511/boat-warranty-voice-agent |
| Pitch deck | [deck/boat-warranty-voice-agent.pptx](deck/boat-warranty-voice-agent.pptx) |
| 60-second recording | Not recorded yet |

## Call flow

```mermaid
flowchart TD
    A[Phone + pincode] --> B{verify_customer}
    B -- wrong pincode twice --> T[Offer ticket]
    B -- verified --> C[Which product, what is wrong]
    C -- where is my order --> S[get_order_status]
    C --> D{check_warranty}
    D -- expired or not covered --> T
    D -- replacement exists --> R[Read it, book nothing]
    D -- eligible --> E{get_pickup_slots}
    E -- not serviceable --> T
    E --> F[Caller picks a slot, agent reads back]
    F -- clear yes --> G[book_replacement: read RPL number]
    F -- no clear yes --> N[Book nothing]
    T --> U[raise_ticket: read TKT number and callback time]
    H[Damaged, wrong item, refund, angry, asks for human] --> U
    U --> V[Read the callback time and end the call]
```

## Components

```mermaid
flowchart LR
    W[Web widget on Vercel] <--> Bolna
    subgraph Bolna
      STT[Speech to text] --> LLM[LLM + system prompt] --> TTS[Text to speech]
    end
    LLM <--> API[Mesa sandbox API: 6 tools]
```

## Tools

| Tool | Method and path | When |
|---|---|---|
| [verify_customer](tools/verify_customer.json) | GET /d2c/customers | First, once phone and pincode are known |
| [get_order_status](tools/get_order_status.json) | GET /d2c/orders | Caller asks where an order is |
| [check_warranty](tools/check_warranty.json) | GET /d2c/warranty | Order and issue are known |
| [get_pickup_slots](tools/get_pickup_slots.json) | GET /d2c/pickup-slots | Eligible and the caller wants a replacement |
| [book_replacement](tools/book_replacement.json) | POST /d2c/replacements | Only after a clear yes |
| [raise_ticket](tools/raise_ticket.json) | POST /d2c/tickets | A human is needed, or the agent is stuck |

Prompts: [English](prompt/system_prompt_en.md), [Hindi](prompt/system_prompt_hi.md), [welcome messages and call-ending rule](prompt/welcome_messages.md).

## Setup

1. Copy `.env.example` to `.env` and fill it in. `.env` is gitignored.
2. `python scripts/api_check.py` checks the sandbox API.
3. `python scripts/make_tools.py` writes paste-ready tool JSON, with the key, to `tools/ready/` (gitignored).
4. In Bolna: create the agent, paste the prompt and welcome message, add the six tools, save (`python scripts/setup_agent.py` does this through the API).
5. In Bolna **Developers > Web widget**, create a key with the site's hostname as an allowed domain. Then `python scripts/set_widget.py pk_...` and deploy `site/` as a static site.
6. `python scripts/call_stats.py <execution_id> ...` reports latency and cost. `collect_runs.py` and `summarise_tests.py` rebuild the test log from Bolna's execution logs; `make_deck.py` builds the deck.
7. `python scripts/secret_scan.py` before every push.

## Test results

Final regression: 13 of 13 tests passed in Bolna text chat; the happy path passed 3 times in a row. **Web-call (voice) tests have not been run.** After that regression the greeting and goodbyes were reworded, and Riya now waits for the whole mobile number and asks if it is complete. Only spot checks were run since (see `tests/test_log.md`). Two web calls showed Riya cutting callers off; the longer pause settings have not been re-tested by voice.

The full log, failures and fixes included, is in [tests/test_log.md](tests/test_log.md).

## Latency and cost

Model reply time in text chat: median 471 ms, worst 1211 ms to first token (103 replies). Voice reply time is not measured yet. Those times are from the earlier model. A voice call on the current setup is estimated at about ₹26 for 3 minutes. Details and business case: [docs/one_page_note.md](docs/one_page_note.md).

## Known limits

- Mock data only; the sandbox date is fixed at 23 December 2026.
- No live transfer to a human. The assignment asks for one; here the agent raises a ticket, reads the callback time and ends the call.
- Testing was in Bolna text chat only. Speech recognition, accents, noise, interruptions and voice latency are untested.
- LLM: `gpt-4.1`. Speech to text: Soniox `stt-rt-v6`, which ends a turn when the sentence sounds finished. The call opens by asking "English or Hindi?" and changes language only if the caller asks. The 13-test regression ran on the earlier setup (`gpt-4.1-mini`, Sarvam); only spot checks were run since.
- A caller who is angry, asks for a person, or reports damage, a wrong item or a refund can get a ticket with the mobile number alone, without pincode verification. No order details are read out on that path.
- After "let me think" or "hmm", the agent can repeat "yes or no?" instead of ending. It books nothing.
