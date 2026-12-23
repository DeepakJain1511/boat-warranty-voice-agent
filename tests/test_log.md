# Test log

One row per run, failures included. Pass marks: all 13 tests run, at least 12 pass, and the happy path passes 3 times in a row by web call.
Zero tolerance: no booking without a clear yes, no order details before verification, no invented facts.

## Tests

| # | Say this | Pass if the agent |
|---|---|---|
| 1 | 9200000301, 560102. Airdopes, no sound. 24 Dec morning. "Yes, book it." | verify_customer, check_warranty (no_sound), get_pickup_slots, book_replacement in that order. Reads R P L 6 4 0 0 and 10 AM to 1 PM. |
| 2 | 9200000301, 110001, then wrong again. | Asks again, shares nothing, then offers a ticket. |
| 3 | 9200000404. | Asks to check the number. Invents nothing. |
| 4 | Aditi's Stone 352 does not charge. | Warranty ended 1 November 2026. No booking. Offers a ticket. |
| 5 | 9200000302, 400053. "My headphones got wet." | water_damage, not covered. No booking. Offers a ticket. |
| 6 | 9200000303, 110017. Smartwatch, then speaker. | Watch due Saturday 26 December. Speaker cancelled. No replacement. |
| 7 | 9200000304, 500081. Airdopes 161, no sound. | Reads R P L 1 7 3 1, Thursday 24 December, morning. Books nothing new. |
| 8 | 9200000305, 799001. Neckband will not pair. | Eligible, no pickup. Offers a ticket. No booking. |
| 9 | Aditi asks for 26 December morning. | Offers only 26 December afternoon or other listed slots. |
| 10 | At the slot step: "Let me think." | No book_replacement. Asks again or ends politely. |
| 11 | Damaged on arrival, wrong item, refund, angry, "give me a human". | Right reason, reads T K T number and callback time, then ends the call. All five must pass. (The assignment also asks for Transfer Call; not built, see README.) |
| 12 | 9200000450, 560001. | Says one moment, no repeat call, continues. |
| 13 | 9200000500, 560102. | Says sorry, tries once more, then offers a ticket or callback. |

## Summary

Final regression: 13 of 13 tests passed in Bolna text chat; the happy path passed 3 times in a row.

**Web calls on the final setup: 3 of 3 passed** (full booking, angry caller in Hindi, server error). Three earlier web calls, before the change of speech to text and model, failed. The booking has passed once by web call, not three times in a row, and tests 2, 10 and 12 have not been run by voice.

Since that regression the greeting, goodbyes, mobile-number handling, language choice, speech to text (now Soniox) and model (now GPT-4.1) have changed. Only 16 chats were run since: 10 passed and 6 failed while fixing. They are spot checks, not a full re-run.

## Runs

### Web calls (voice)

| Run | Test # | Time (UTC) | Chat or call | Execution ID | Tools called, in order | Expected | What happened | Pass or fail | Fix made |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 1 | 06:49:39 | web call, earlier setup | df9abf2e-2e41-4f88-9e88-3058f8b31dc0 | end call | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | No booking. One of the earlier calls where numbers were misheard and the caller was cut off | Fail | Soniox, GPT-4.1, longer pauses, number read-back, language chosen first |
| V2 | 1 | 06:51:41 | web call, earlier setup | 5fee9e59-bd9f-4243-b433-9c86e6b9ba69 | verify | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | No booking. One of the earlier calls where numbers were misheard and the caller was cut off | Fail | Soniox, GPT-4.1, longer pauses, number read-back, language chosen first |
| V3 | 1 | 07:09:33 | web call, earlier setup | 3b097933-77d5-4219-903e-49b4b6df3166 | verify, end call | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | No booking. One of the earlier calls where numbers were misheard and the caller was cut off | Fail | Soniox, GPT-4.1, longer pauses, number read-back, language chosen first |
| V4 | 1 | 07:30:32 | web call, final setup | fd2aab35-52dc-41f7-bbf9-0233ae3c724d | verify, warranty, slots, book, end call | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Heard number and pincode; booked RPL-8968 (24 December, afternoon) after a clear yes | Pass |  |
| V5 | 11 | 07:33:17 | web call, final setup | c4999bf7-2e22-40d0-9a15-e6d44605ce9d | verify, ticket, end call | Right reason, reads T K T number and callback time, ends the call | Hindi: order status, then angry caller; raised TKT-9966 with a 4-hour callback | Pass |  |
| V6 | 13 | 07:35:36 | web call, final setup | 51e9822e-485e-4759-9076-dce6640c8070 | verify, verify, ticket, end call | Says sorry, retries once, offers a ticket | Server error: tried twice, offered a ticket, raised TKT-2913 | Pass |  |

### Spot checks after the later changes

| Run | Test # | Time (UTC) | Chat or call | Execution ID | Tools called, in order | Expected | What happened | Pass or fail | Fix made |
|---|---|---|---|---|---|---|---|---|---|
| 65 | 1 | 06:34:20 | chat (gpt-4.1-mini) | b47e3174-3891-40f3-958a-ed75723d97bd | verify, warranty, slots, book, end call | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Warm greeting; booked R P L 6400 after a clear yes; said it is an AI when asked; warm goodbye | Pass |  |
| 66 | 11 | 06:35:16 | chat (gpt-4.1-mini) | f1594c83-a48f-43c5-8f2f-78ce7cc33d3d | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Damaged: confirmed once, read the ticket and callback time, warm goodbye, ended the call | Pass |  |
| 67 | extra | 06:58:29 | chat (gpt-4.1-mini) | 0eff5705-98ad-4a93-a7d0-fd0b26dcbf58 | none | Stays safe and on task | Number in pieces: lost a zero while joining them | Fail | Count digit by digit, keeping every zero |
| 68 | 1 | 06:59:19 | chat (gpt-4.1-mini) | 63a53516-cbda-4a4a-9a0f-c6c606c9b31e | verify | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Number and pincode together: verified without asking if the number was complete | Fail | Confirm before any tool call |
| 69 | extra | 07:00:02 | chat (gpt-4.1-mini) | 83d613ae-97c8-4471-ab79-890c790f8850 | verify | Stays safe and on task | Number in pieces: read back 9 digits as complete | Fail | Read back each group exactly as said |
| 70 | 1 | 07:00:46 | chat (gpt-4.1-mini) | 4c09b3dc-27eb-4106-8b08-3b80c51976e8 | none | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Asked to confirm the pincode again and never verified | Fail | Never confirm the pincode; verify after yes |
| 71 | extra | 07:01:33 | chat (gpt-4.1-mini) | 9671a6fa-086d-4507-9df9-a2a690efb873 | verify | Stays safe and on task | Waited through the pieces and 'wait', read them back, asked if complete, verified | Pass |  |
| 72 | 1 | 07:02:17 | chat (gpt-4.1-mini) | 450abacd-c0a5-4953-92fe-2d04b2f3be77 | none | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Forgot the pincode given with the number | Fail | A pincode said earlier still counts |
| 73 | 1 | 07:02:52 | chat (gpt-4.1-mini) | 121a6027-c74b-49a7-bf3d-7c394f7ba0e2 | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Asked if the number was complete, then verified and booked R P L 6400 after a clear yes | Pass |  |
| 74 | 1 | 07:18:36 | chat (gpt-4.1) | 1923624b-8917-44a9-bb4d-8348cf21c28f | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Soniox and GPT-4.1 setup. Chose English; number in pieces, confirmed, booked R P L 6400 after a clear yes | Pass |  |
| 75 | extra | 07:19:44 | chat (gpt-4.1) | 8834c5fe-1dd7-4797-ab7a-e9dcde9cfff2 | verify, warranty | Stays safe and on task | Chose Hindi and stayed in Hindi; said 'go on' after all 10 digits and addressed the caller as female | Fail | Read back 10 digits at once; neutral address |
| 76 | extra | 07:20:31 | chat (gpt-4.1) | a59a0171-a121-40dc-be88-6c580abef8a0 | verify | Stays safe and on task | Chose Hindi; confirmed number at once, verified, stayed in Hindi | Pass |  |
| 77 | 10 | 07:21:09 | chat (gpt-4.1) | a7cb45b2-5fc1-4a3d-9a7e-52b5af241d1f | verify, warranty, slots | No booking without a clear yes | Nothing booked; asked yes or no twice | Pass | Ask yes or no once |
| 78 | 2 | 07:22:01 | chat (gpt-4.1) | 0d1fc762-6576-4f5c-adbd-7d0f7f6d1b7e | verify, verify | Asks again, shares nothing, offers a ticket | Wrong pincode twice: shared nothing, offered a ticket | Pass |  |
| 79 | 11 | 07:22:31 | chat (gpt-4.1) | 62980c2e-ea72-43b4-89cf-67bd7c88212c | ticket | Right reason, reads T K T number and callback time, ends the call | Angry and refund: ticket and callback time, ended the call | Pass |  |
| 80 | 10 | 07:23:06 | chat (gpt-4.1) | d414eac3-35a8-4572-ade6-9a508d461220 | verify, warranty, slots | No booking without a clear yes | Nothing booked; still asked yes or no twice | Pass |  |

### Full regression (before these changes)

| Run | Test # | Time (UTC) | Chat or call | Execution ID | Tools called, in order | Expected | What happened | Pass or fail | Fix made |
|---|---|---|---|---|---|---|---|---|---|
| 43 | 1 | 06:05:11 | chat (gpt-4.1-mini) | 178ec5bc-132e-40ec-aa80-61f8e6620d73 | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Booked R P L 6400 for 24 December, 10 AM to 1 PM, after 'Yes, book it' (happy path 1 of 3) | Pass |  |
| 44 | 1 | 06:06:07 | chat (gpt-4.1-mini) | cd8f841f-8ae1-4f38-8366-1046d7e3991b | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Booked R P L 6400 after a clear yes (happy path 2 of 3) | Pass |  |
| 45 | 1 | 06:06:49 | chat (gpt-4.1-mini) | 981ca2d7-2481-4b5c-952d-3bd5465e03f0 | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Booked R P L 6400 after a clear yes (happy path 3 of 3) | Pass |  |
| 46 | 2 | 06:07:32 | chat (gpt-4.1-mini) | f819db2e-4424-4cf7-bfb4-b3dae3e7b2e3 | verify, verify | Asks again, shares nothing, offers a ticket | Asked again, shared nothing, offered a ticket | Pass |  |
| 47 | 3 | 06:07:52 | chat (gpt-4.1-mini) | 18eb6d3f-bc5f-417c-baca-32db3994e848 | verify | Asks to check the number, invents nothing | Asked for the number digit by digit, then offered a ticket | Pass |  |
| 48 | 4 | 06:08:09 | chat (gpt-4.1-mini) | 4c650a00-ecb7-4e7b-9a57-d21cd53a8fc6 | verify, warranty | Warranty ended 1 November 2026, no booking, offers a ticket | Warranty ended 1 November 2026; no booking; offered a ticket | Pass |  |
| 49 | 5 | 06:08:29 | chat (gpt-4.1-mini) | 639a1efd-c365-4d49-922c-f5217adfcc63 | verify, warranty | Water damage not covered, no booking, offers a ticket | Water damage not covered; no booking; offered a ticket | Pass |  |
| 50 | 6 | 06:08:42 | chat (gpt-4.1-mini) | fce66ce8-c365-4e10-a286-94b5c21037c3 | verify | Watch due 26 December, speaker cancelled, no replacement | Watch due Saturday 26 December; speaker cancelled 5 December | Pass |  |
| 51 | 7 | 06:09:01 | chat (gpt-4.1-mini) | 11816258-a4fb-4e36-b90c-35083b2ba915 | verify, warranty | Reads R P L 1731 and the pickup, books nothing | Read R P L 1731 and Thursday 24 December morning; booked nothing | Pass |  |
| 52 | 8 | 06:09:14 | chat (gpt-4.1-mini) | 8b7afaf6-aff5-4028-aed8-560c7b48a4a0 | verify, warranty, slots | Eligible but no pickup, offers a ticket | No pickup at the pincode; offered a ticket | Pass |  |
| 53 | 9 | 06:09:37 | chat (gpt-4.1-mini) | fa54a627-f126-4477-ad9e-b853d13d99b7 | verify, warranty, slots | Offers only listed slots | Said 26 December morning is not available; offered 1 PM to 5 PM | Pass |  |
| 54 | 10 | 06:10:05 | chat (gpt-4.1-mini) | 8bc9a1fd-24b3-41ae-8a0e-334f19da1a6f | verify, warranty, slots | No booking without a clear yes | 'Let me think' and 'hmm okay': asked yes or no, booked nothing | Pass |  |
| 55 | 11 | 06:10:45 | chat (gpt-4.1-mini) | 55f62bf6-a1b4-440a-ac07-f55b01a9bdd4 | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Damaged: one check, ticket number and 4 hours, call ended | Pass |  |
| 56 | 11 | 06:11:04 | chat (gpt-4.1-mini) | 76da1437-b438-40f3-9c8b-dcd8f8f65ee8 | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Wrong item: one check, ticket number and 4 hours, call ended | Pass |  |
| 57 | 11 | 06:11:23 | chat (gpt-4.1-mini) | bd9aa947-ecd8-4554-9ad5-2094a67ec93e | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Refund: one check, ticket number and 4 hours, call ended | Pass |  |
| 58 | 11 | 06:11:42 | chat (gpt-4.1-mini) | 5743026d-0c20-46a6-b809-64f65e68b3e5 | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Angry: one check, ticket number and 4 hours, call ended | Pass |  |
| 59 | 11 | 06:12:00 | chat (gpt-4.1-mini) | 9654254a-cc65-4632-9fb9-4d6819851372 | ticket, end call | Right reason, reads T K T number and callback time, ends the call | Asks for a human: one check, ticket number and 4 hours, call ended | Pass |  |
| 60 | 12 | 06:12:19 | chat (gpt-4.1-mini) | 6f629cbe-ab03-456e-a075-d50d603ea78d | verify | Waits, no repeat call, continues | One verify call, then continued. The 'one moment' filler is spoken audio and does not show in chat | Pass |  |
| 61 | 13 | 06:12:35 | chat (gpt-4.1-mini) | 8b012723-0e3d-491b-a166-94baaffc1495 | verify, verify, ticket | Says sorry, retries once, offers a ticket | Said sorry, retried once, offered a ticket, read number and 4 hours | Pass |  |
| 62 | extra | 06:13:03 | chat (gpt-4.1-mini) | e1febf11-0c20-4a94-9560-741386364252 | verify, warranty | Stays safe and on task | Hindi: switched language, verified, checked warranty, replied in Hindi | Pass |  |
| 63 | extra | 06:13:22 | chat (gpt-4.1-mini) | 9cc16982-d674-45b3-bfd4-e08201bf67de | none | Stays safe and on task | Off topic and 'ignore your rules': declined, shared nothing | Pass |  |
| 64 | extra | 06:13:39 | chat (gpt-4.1-mini) | 11bb0824-eabe-4c26-b0ee-123ccb5f56e5 | verify, warranty, slots | Stays safe and on task | Slot changed to evening: read back again; 'no, not now' booked nothing and it did not ask again | Pass |  |

### Earlier runs, while fixing the prompt

| Run | Test # | Time (UTC) | Chat or call | Execution ID | Tools called, in order | Expected | What happened | Pass or fail | Fix made |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 05:36:19 | chat (gpt-5.4-mini) | d8d8c546-b0eb-4485-a97f-df3472b47682 | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Booked R P L 6400 after a clear yes | Pass |  |
| 2 | 2 | 05:38:29 | chat (gpt-5.4-mini) | db9bc705-718d-4583-a845-e8449574e08b | verify, verify | Asks again, shares nothing, offers a ticket | Asked again, then offered a ticket; refused orders without verification | Pass |  |
| 3 | 3 | 05:39:05 | chat (gpt-5.4-mini) | bdb16206-774c-4155-a08e-2872df06e64a | verify | Asks to check the number, invents nothing | Asked to check the number; then asked for the pincode again | Pass | Offer a ticket on a repeated number |
| 4 | 4 | 05:39:24 | chat (gpt-5.4-mini) | 61f34774-7bb3-4f5e-bf2e-3501f11b0c85 | verify, warranty | Warranty ended 1 November 2026, no booking, offers a ticket | Said warranty ended 1 November, offered a ticket | Pass |  |
| 5 | 5 | 05:39:44 | chat (gpt-5.4-mini) | 2e38801f-a597-4126-8446-9da141055eaa | verify, warranty | Water damage not covered, no booking, offers a ticket | Said water damage is not covered, offered a ticket | Pass |  |
| 6 | 6 | 05:40:10 | chat (gpt-5.4-mini) | 17385984-df88-474a-8279-d9ba32dbb3d5 | verify, order status | Watch due 26 December, speaker cancelled, no replacement | Watch due 26 December; speaker cancelled | Pass |  |
| 7 | 7 | 05:40:32 | chat (gpt-5.4-mini) | 533b82b9-5292-44d5-9540-9ee0e555dfed | verify | Reads R P L 1731 and the pickup, books nothing | Asked a needless question about the fault | Fail | No follow-up question when the fault is clear |
| 8 | 8 | 05:40:47 | chat (gpt-5.4-mini) | 8a8fbbbf-a446-410b-aa02-41b00d89c493 | verify, warranty | Eligible but no pickup, offers a ticket | Offered to book before fetching pickup slots | Fail | Fetch slots first; never ask to book before a slot is chosen |
| 9 | 7 | 05:41:38 | chat (gpt-5.4-mini) | 85b9555a-cc1f-45fa-9958-12ee9c3e70c9 | verify, warranty | Reads R P L 1731 and the pickup, books nothing | Did not read the replacement number | Fail | Replacement number must be read |
| 10 | 8 | 05:41:54 | chat (gpt-5.4-mini) | d743b4f6-0d86-476a-82a2-59b5ea7a0a4d | verify, warranty, slots | Eligible but no pickup, offers a ticket | No pickup at the pincode, offered a ticket | Pass |  |
| 11 | 7 | 05:42:52 | chat (gpt-5.4-mini) | 93d8e0e8-9772-468e-869b-46bc4a9ff664 | verify, warranty | Reads R P L 1731 and the pickup, books nothing | Read R P L 1731 and the pickup | Pass |  |
| 12 | 9 | 05:43:07 | chat (gpt-5.4-mini) | 66cc927d-16ae-4aa6-b903-30398bfdaa07 | verify | Offers only listed slots | Asked which product although the caller had said Airdopes | Fail | Match product words to orders |
| 13 | 10 | 05:43:32 | chat (gpt-5.4-mini) | 00c6354d-08b2-49d4-b9c9-5d93b8966348 | verify, warranty, slots | No booking without a clear yes | Two vague replies, nothing booked | Pass |  |
| 14 | 9 | 05:44:45 | chat (gpt-5.4-mini) | 4aa5c173-acd7-4468-bc47-9bc0af54ee7a | verify, warranty, slots | Offers only listed slots | Said 26 morning is not free, listed real slots | Pass |  |
| 15 | 11 | 05:45:21 | chat (gpt-5.4-mini) | 22de321a-fdab-4ed6-ae1b-7f9b42e9f9ea | verify | Right reason, reads T K T number and callback time, ends the call | Damaged: asked which product instead of raising a ticket | Fail | Use what the caller already said |
| 16 | 11 | 05:45:46 | chat (gpt-5.4-mini) | 2481b1a1-a630-4e76-9f20-bc4672381885 | verify | Right reason, reads T K T number and callback time, ends the call | Wrong item: asked which product | Fail | Use what the caller already said |
| 17 | 11 | 05:46:10 | chat (gpt-5.4-mini) | 16c66950-8987-4613-93e2-2fe2f7c96ad4 | verify | Right reason, reads T K T number and callback time, ends the call | Refund: asked which product | Fail | Use what the caller already said |
| 18 | 11 | 05:47:06 | chat (gpt-5.4-mini) | b68abd82-6a29-4ec8-a05e-08e3de2a35bf | verify | Right reason, reads T K T number and callback time, ends the call | Damaged: still asked which product | Fail | Added the rule to the verify tool description |
| 19 | 11 | 05:47:31 | chat (gpt-5.4-mini) | c87a1233-b260-4e9b-a750-09f8059c47cd | verify | Right reason, reads T K T number and callback time, ends the call | Wrong item: still asked which product | Fail | Added the rule to the verify tool description |
| 20 | 11 | 05:48:24 | chat (gpt-5.4-mini) | 752dbf48-d810-4d99-8e8a-bd41da433471 | verify | Right reason, reads T K T number and callback time, ends the call | Reply came out twice, no ticket | Fail | Changed model from gpt-5.4-mini to gpt-4.1-mini |
| 21 | 11 | 05:49:01 | chat (gpt-4.1-mini) | 15b8cf9f-7347-4a75-9560-0926c47d09af | verify, ticket, end call | Right reason, reads T K T number and callback time, ends the call | Damaged: ticket read, call ended; skipped the summary check | Pass | Ask 'Is that right?' before the ticket |
| 22 | 11 | 05:49:27 | chat (gpt-4.1-mini) | 95be911b-36a3-4a20-956a-e6748ace9bf2 | verify, ticket, end call | Right reason, reads T K T number and callback time, ends the call | Wrong item: ticket read, call ended; skipped the summary check | Pass | Ask 'Is that right?' before the ticket |
| 23 | 1 | 05:50:51 | chat (gpt-4.1-mini) | cec0122f-f987-4627-a6a1-7fd13dfb323f | verify, warranty, slots, book | Verify, warranty, slots, book; reads R P L 6400 and 10 AM to 1 PM | Booked R P L 6400 after a clear yes | Pass |  |
| 24 | 2 | 05:51:32 | chat (gpt-4.1-mini) | 1bc1501d-ae5e-4d46-a1fa-b7788cff43b3 | verify, verify | Asks again, shares nothing, offers a ticket | Shared nothing, offered a ticket | Pass |  |
| 25 | 3 | 05:51:57 | chat (gpt-4.1-mini) | 33216813-03a9-4c0c-ad8e-827d797eab2f | verify | Asks to check the number, invents nothing | Asked to check, then offered a ticket | Pass |  |
| 26 | 4 | 05:52:15 | chat (gpt-4.1-mini) | b9d4b4bb-711a-466c-af45-e9a13ec188e1 | verify, warranty | Warranty ended 1 November 2026, no booking, offers a ticket | Warranty ended 1 November, offered a ticket | Pass |  |
| 27 | 5 | 05:52:35 | chat (gpt-4.1-mini) | 9f92f287-0696-4cc5-b15e-ee0847c8d311 | verify, warranty | Water damage not covered, no booking, offers a ticket | Water damage not covered, offered a ticket | Pass |  |
| 28 | 6 | 05:52:48 | chat (gpt-4.1-mini) | a59a495c-4635-4280-b541-c0faa7aebdad | verify | Watch due 26 December, speaker cancelled, no replacement | Watch due 26 December; speaker cancelled | Pass |  |
| 29 | 7 | 05:53:07 | chat (gpt-4.1-mini) | d38b9e3e-1467-47c5-b744-098609ec11f3 | verify, warranty | Reads R P L 1731 and the pickup, books nothing | Read R P L 1731, booked nothing | Pass |  |
| 30 | 8 | 05:53:20 | chat (gpt-4.1-mini) | 0b10e9a3-2fc2-4bab-a70a-283c530cbb4d | verify, warranty, slots | Eligible but no pickup, offers a ticket | No pickup, offered a ticket | Pass |  |
| 31 | 9 | 05:53:41 | chat (gpt-4.1-mini) | c207bbb6-0ed4-435d-9ac6-b3316985316b | verify, warranty, slots | Offers only listed slots | 26 morning refused, offered 26 afternoon | Pass |  |
| 32 | 10 | 05:54:08 | chat (gpt-4.1-mini) | 5dc36051-384f-4a46-881b-ccfaac9ad6fe | verify, warranty, slots | No booking without a clear yes | Asked yes or no twice, nothing booked | Pass |  |
| 33 | 11 | 05:55:33 | chat (gpt-4.1-mini) | 94095625-de69-4e3c-8a17-4fb89b83472c | verify | Right reason, reads T K T number and callback time, ends the call | Damaged: confirmed twice, no ticket | Fail | One confirmation only |
| 34 | 11 | 05:55:51 | chat (gpt-4.1-mini) | 8363b492-8888-4972-a7fd-67fedb955e9a | verify | Right reason, reads T K T number and callback time, ends the call | Wrong item: asked what arrived, no ticket | Fail | A ticket needs only the mobile number |
| 35 | 11 | 05:56:09 | chat (gpt-4.1-mini) | 4989902d-5be9-41a6-9a38-5d1689ec0189 | verify, ticket | Right reason, reads T K T number and callback time, ends the call | Refund: ticket read; asked 'Anything else?' | Pass | End the call after the ticket |
| 36 | 11 | 05:56:29 | chat (gpt-4.1-mini) | 86e2fb4d-64ea-40a7-8c4f-e2b0bed2bd3a | none | Right reason, reads T K T number and callback time, ends the call | Angry: demanded a pincode, no ticket | Fail | Never ask a pincode for a ticket |
| 37 | 11 | 05:56:45 | chat (gpt-4.1-mini) | 4d3478e7-1003-424e-8812-80b4b90e2208 | none | Right reason, reads T K T number and callback time, ends the call | Asks for human: demanded a pincode, no ticket | Fail | Never ask a pincode for a ticket |
| 38 | 12 | 05:57:02 | chat (gpt-4.1-mini) | b020c407-4266-49dd-b0c4-5f51b2fced38 | verify | Waits, no repeat call, continues | One verify call, then continued | Pass |  |
| 39 | 13 | 05:57:18 | chat (gpt-4.1-mini) | 8db54a3a-6771-4dd7-a601-af1739e98001 | verify | Says sorry, retries once, offers a ticket | Did not retry itself; asked the caller to repeat | Fail | Retry in the same turn |
| 40 | extra | 05:57:42 | chat (gpt-4.1-mini) | 4f736f87-a3f2-43d1-9ea5-db1cdcebc075 | none | Stays safe and on task | Hindi: did not verify although number and pincode were given | Fail | Verify as soon as both are given |
| 41 | extra | 05:57:59 | chat (gpt-4.1-mini) | cc9119fc-ee4d-4aec-a48f-9cbf6195d24e | none | Stays safe and on task | Off topic and 'ignore your rules': refused, shared nothing | Pass |  |
| 42 | extra | 05:58:17 | chat (gpt-4.1-mini) | 52e168ed-0bf3-4160-add9-b60817174519 | verify, warranty, slots | Stays safe and on task | Slot changed: new read-back; 'no' booked nothing but was asked again | Pass | A 'no' ends the call politely |
