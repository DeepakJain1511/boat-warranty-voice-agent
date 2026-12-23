"""Saves every execution (tools called, model, first-token times) to tests/executions.json and prints a summary."""
import sys,json,re; sys.path.insert(0,'scripts')
import runs
from envfile import require
key=require("BOLNA_API_KEY"); aid=require("BOLNA_AGENT_ID")
items=[]
page=1
while True:
    d=runs.get(f"/v2/agent/{aid}/executions?page_size=50&page_number={page}",key)
    items+=d["data"]
    if not d.get("has_more") or page>5: break
    page+=1
out=[]
for it in sorted(items,key=lambda x:x.get("created_at") or ""):
    e=runs.get("/executions/"+it["id"],key)
    # Voice calls can carry a caller's real name and number. This file is public, so only text chats are saved.
    if e.get("conversation_duration"):
        continue
    rows=runs.get(f"/executions/{it['id']}/log",key).get("data") or []
    users=[str(r["data"]) for r in rows if r.get("component")=="chat_message" and r.get("type")=="request"]
    models=sorted({str(r.get("model")) for r in rows if r.get("component")=="llm" and r.get("model")})
    calls=[]
    for n,a,r in runs.tool_calls(it["id"],key):
        calls.append(n)
    out.append(dict(id=it["id"],time=str(e.get("created_at"))[11:19],cost=e.get("total_cost"),users=users,tools=calls,models=models,
                    ttft=[t.get("time_to_first_token") for t in ((e.get("latency_data") or {}).get("llm") or {}).get("turns",[])],
                    model=list((e.get("usage_breakdown") or {}).get("llmModel",{}))))
json.dump(out,open('tests/executions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for o in out:
    if o["users"]:
        print(o["id"][:8],o["time"],",".join(o["model"]),len(o["users"]),"|",runs.redact(o["users"][0])[-60:],"|",">".join(t.replace('verify_customer','V').replace('check_warranty','W').replace('get_pickup_slots','S').replace('book_replacement','B').replace('raise_ticket','T').replace('get_order_status','O').replace('end_call','E') for t in o["tools"]))
    else:
        print(o["id"][:8],o["time"],"(no messages)",o["cost"])
