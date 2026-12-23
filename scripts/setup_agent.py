"""Configure the Bolna agent from the files in this repo, through Bolna's API.

Reads BOLNA_API_KEY, BOLNA_AGENT_ID and MESA_API_KEY from .env and never prints them.
Usage: python scripts/setup_agent.py [--model gpt-4.1]
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request

from envfile import ROOT, require, tls_context

API = "https://api.bolna.ai/v2/agent/"
KEYWORDS = "boAt, Airdopes, pincode"
CONTEXT = ("Warranty support calls in India. Callers say a 10-digit mobile number and a 6-digit pincode, "
           "often in small groups with pauses between them.")


def redact(text):
    return re.sub(r"mesa-s1-[A-Za-z0-9_-]+|bn-[A-Za-z0-9_-]{8,}|\+\d{10,}", "[redacted]", text)


def bolna(method, agent_id, key, body=None):
    request = urllib.request.Request(
        API + agent_id, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "User-Agent": "setup-script"})
    try:
        with urllib.request.urlopen(request, timeout=60, context=tls_context()) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"Bolna {method} failed, HTTP {error.code}: "
                 + redact(error.read().decode("utf-8", "replace"))[:1500])


def section(path, heading):
    text = (ROOT / path).read_text(encoding="utf-8")
    return text.split(heading, 1)[1].split("\n#", 1)[0].strip()


def read(path):
    return (ROOT / path).read_text(encoding="utf-8").strip()


def tools(mesa_key):
    definitions, params = [], {}
    for name in ("verify_customer", "get_order_status", "check_warranty",
                 "get_pickup_slots", "book_replacement", "raise_ticket"):
        tool = json.loads(read(f"tools/{name}.json").replace("__MESA_API_KEY__", mesa_key))
        value = tool.pop("value")
        definitions.append(tool)
        params[name] = dict(value, pre_call_message=tool["pre_call_message"])
    return {"tools": definitions, "tools_params": params}


def voice(language):
    return {"provider": "sarvam", "stream": True, "buffer_size": 150, "audio_format": "wav",
            "provider_config": {"voice": "Priya", "voice_id": "priya", "model": "bulbul:v3",
                                "language": language}}


def ears(language):
    # Soniox ends a turn when the sentence sounds finished, not after a fixed silence, which suits spoken numbers.
    return {"provider": "soniox", "model": "stt-rt-v6", "language": language, "stream": True,
            "sampling_rate": 16000, "encoding": "linear16", "endpointing": 700, "keywords": KEYWORDS,
            "context": CONTEXT}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="gpt-4.1")
    parser.add_argument("--provider", default="openai")
    args = parser.parse_args()

    key, agent_id = require("BOLNA_API_KEY"), require("BOLNA_AGENT_ID")
    mesa_key = require("MESA_API_KEY")
    english, hindi = read("prompt/system_prompt_en.md"), read("prompt/system_prompt_hi.md")
    welcome_en = section("prompt/welcome_messages.md", "## English")
    welcome_hi = section("prompt/welcome_messages.md", "## Hindi")
    ending = section("prompt/welcome_messages.md", '# When the agent ends the call (Bolna "hang up using a prompt")')

    agent = bolna("GET", agent_id, key)
    task = agent["tasks"][0]
    config = task["task_config"]
    config.update({
        # Wait longer before replying, so a caller reading out a number is not cut off.
        "incremental_delay": 900,
        "number_of_words_for_interruption": 3,
        "noise_cancellation_level": None,  # web calls already suppress noise; a second filter can clip digits
        "check_if_user_online": True,
        "trigger_user_online_message_after": 15,
        "check_user_online_message": {"en": "Are you still with me?", "hi": "क्या आप अभी भी मेरे साथ हैं?"},
        "hangup_after_silence": 35,
        "call_terminate": 480,
        "hangup_after_LLMCall": True,
        "call_cancellation_prompt": ending,
    })
    tools_config = task["tools_config"]
    llm = tools_config["llm_agent"]["llm_config"]
    llm.update({"model": args.model, "provider": args.provider, "family": "openai",
                "temperature": 0.1, "max_tokens": 200})
    llm["reasoning_effort"] = None
    if args.model.startswith("gpt-5"):
        llm.update({"reasoning_effort": "none", "temperature": 1})  # no thinking time; Bolna requires temperature 1
    llm.pop("min_p", None)
    llm.pop("top_k", None)
    tools_config["api_tools"] = tools(mesa_key)
    tools_config["transcriber"] = ears("en")
    tools_config["synthesizer"] = voice("en")
    tools_config["multilingual_config"] = {
        "enabled": True,
        "active_language": "en",
        # Change language only when the caller asks for it, such as answering "English or Hindi?".
        "language_switch_trigger": "caller_requested",
        "languages": {
            "en": {"transcriber": ears("en"), "synthesizer": voice("en"),
                   "system_prompt": english, "welcome_message": welcome_en, "agent_name": "Riya"},
            "hi": {"transcriber": ears("hi"), "synthesizer": voice("hi"),
                   "system_prompt": hindi, "welcome_message": welcome_hi, "agent_name": "रिया",
                   "handoff_message": "ज़रूर, हम हिन्दी में बात करेंगे। कृपया अपना registered mobile number बताइए।"},
        },
    }

    body = {
        "agent_config": {"agent_name": "boAt Warranty Agent", "agent_welcome_message": welcome_en,
                         "webhook_url": agent.get("webhook_url"), "tasks": [task]},
        "agent_prompts": {"task_1": {"system_prompt": english}},
    }
    print("update:", bolna("PUT", agent_id, key, body).get("status"))

    saved = bolna("GET", agent_id, key)
    task = saved["tasks"][0]
    tools_config = task["tools_config"]
    llm = tools_config["llm_agent"]["llm_config"]
    multilingual = tools_config.get("multilingual_config") or {}
    print("name:", saved.get("agent_name"))
    print("welcome is English:", saved.get("agent_welcome_message") == welcome_en)
    print("prompt saved:", (saved.get("agent_prompts") or {}).get("task_1", {}).get("system_prompt", "").strip() == english)
    print("llm:", llm.get("provider"), llm.get("model"), llm.get("temperature"), llm.get("max_tokens"), llm.get("reasoning_effort"))
    print("tools:", [t["name"] for t in (tools_config.get("api_tools") or {}).get("tools") or []])
    print("languages:", sorted((multilingual.get("languages") or {})), "enabled:", multilingual.get("enabled"))
    print("language switching:", multilingual.get("language_switch_trigger"))
    print("transcriber:", tools_config["transcriber"].get("provider"), tools_config["transcriber"].get("model"),
          "endpointing", tools_config["transcriber"].get("endpointing"))
    print("listening:", {k: task["task_config"].get(k) for k in ("incremental_delay", "number_of_words_for_interruption",
          "noise_cancellation_level", "trigger_user_online_message_after", "hangup_after_silence")})
    print("voice:", tools_config["synthesizer"].get("provider"),
          tools_config["synthesizer"].get("provider_config", {}).get("voice_id"))


if __name__ == "__main__":
    main()
