"""HPMA Week 2 — LangGraph persistence swarm.

What this proves (the Week 2 done-criteria):
  1. Kill-and-resume: state is checkpointed to SQLite after every node.
     `--crash-after-research` hard-kills the process (os._exit) inside the
     draft node; re-running with the same --thread-id resumes at draft
     WITHOUT re-running research (check outputs/node-log.jsonl: research
     appears once for that thread).
  2. Long-term memory: week2/memory.json holds day-1 findings with
     source+date provenance. The recall node loads them; the brief must
     cite them as [M1], [M2], ... No --sources file is needed — using
     memory instead of re-researching is the point of the test.
  3. Approval gate: the graph interrupts before finalize. Nothing is
     "sent" (written to outputs/) until you resume with --approve.
     --reject ends the run and writes nothing.

Provider: Grok/xAI if GROK_API_KEY or XAI_API_KEY is set (default model
grok-4.3, override with GROK_MODEL), else Anthropic, else OpenAI.
--mock needs no key and makes no API call; it proves the plumbing only,
not brief quality.

Cost: PRICE_INPUT_PER_MTOK / PRICE_OUTPUT_PER_MTOK from .env. If unset
and provider is Grok, defaults to 1.25 / 2.50 (the lines your Week 1
costs were recomputed at) and prints a warning to verify them.

Usage (from repo root, after `pip install -r week2/requirements.txt`):
  # 1. No-spend smoke test: crash, resume, approve — all three criteria
  python3 week2/swarm.py --mock --thread-id smoke1 --crash-after-research
  python3 week2/swarm.py --mock --thread-id smoke1            # resumes, pauses at gate
  python3 week2/swarm.py --mock --thread-id smoke1 --approve  # writes outputs/smoke1-memo.md

  # 2. Live day-3 run (uses your Grok key from .env)
  python3 week2/swarm.py --thread-id day3 --update week2/updates-wed.md
  python3 week2/swarm.py --thread-id day3 --approve

Public data only. Memory and updates must never contain agency material.
"""

import argparse
import json
import os
import sys
import urllib.request
from datetime import date
from typing import TypedDict

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MEMORY_PATH = os.path.join(HERE, "memory.json")
CHECKPOINT_PATH = os.path.join(HERE, "checkpoints.sqlite")
OUTPUTS = os.path.join(ROOT, "outputs")
NODE_LOG = os.path.join(OUTPUTS, "node-log.jsonl")
RUN_LOG = os.path.join(ROOT, "runs-week2.jsonl")


class State(TypedDict, total=False):
    thread_id: str
    task: str
    update_text: str
    mock: bool
    crash_after_research: bool
    memories: list
    claims: str
    draft: str
    decision: str
    tokens_in: int
    tokens_out: int


def log_node(thread_id, node):
    os.makedirs(OUTPUTS, exist_ok=True)
    with open(NODE_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"thread_id": thread_id, "node": node,
                            "date": date.today().isoformat()}) + "\n")


# --- model calls (same provider logic as Week 1) ---------------------------

def grok_key():
    return os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY")


def call_model(system, user):
    if grok_key():
        body = {"model": os.environ.get("GROK_MODEL", "grok-4.3"),
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}]}
        req = urllib.request.Request(
            "https://api.x.ai/v1/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Authorization": f"Bearer {grok_key()}",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
        u = data.get("usage", {})
        return (data["choices"][0]["message"]["content"],
                u.get("prompt_tokens", 0), u.get("completion_tokens", 0))
    if os.environ.get("ANTHROPIC_API_KEY"):
        body = {"model": os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
                "max_tokens": 1500, "system": system,
                "messages": [{"role": "user", "content": user}]}
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(body).encode(),
            headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                     "anthropic-version": "2023-06-01",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
        u = data.get("usage", {})
        return ("".join(b.get("text", "") for b in data.get("content", [])),
                u.get("input_tokens", 0), u.get("output_tokens", 0))
    if os.environ.get("OPENAI_API_KEY"):
        body = {"model": os.environ.get("OPENAI_MODEL", "gpt-5"),
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}]}
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
                     "content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
        u = data.get("usage", {})
        return (data["choices"][0]["message"]["content"],
                u.get("prompt_tokens", 0), u.get("completion_tokens", 0))
    raise SystemExit("No API key found. Set GROK_API_KEY (or XAI_API_KEY) "
                     "in .env, or run with --mock.")


def estimate_cost(tok_in, tok_out):
    pin, pout = os.environ.get("PRICE_INPUT_PER_MTOK"), os.environ.get("PRICE_OUTPUT_PER_MTOK")
    if pin is None or pout is None:
        if grok_key():
            print("WARNING: price lines unset; using Grok defaults "
                  "$1.25/$2.50 per Mtok — verify against xAI pricing.",
                  file=sys.stderr)
            pin, pout = "1.25", "2.50"
        else:
            print("WARNING: price lines unset; logging cost $0.00.",
                  file=sys.stderr)
            return 0.0
    return tok_in / 1e6 * float(pin) + tok_out / 1e6 * float(pout)


# --- nodes ------------------------------------------------------------------

def recall(state: State):
    log_node(state["thread_id"], "recall")
    with open(MEMORY_PATH, encoding="utf-8") as f:
        memories = json.load(f)["memories"]
    print(f"[recall] loaded {len(memories)} memories from week2/memory.json")
    return {"memories": memories}


def research(state: State):
    log_node(state["thread_id"], "research")
    mem_block = "\n".join(
        f"[M{i+1}] ({m['date']}, {m['source']}) {m['finding']}"
        for i, m in enumerate(state["memories"]))
    if state["mock"]:
        claims = ("MOCK CLAIMS (plumbing test, no API call):\n" + mem_block +
                  "\nUpdate notes: " + (state["update_text"] or "(none)"))
        return {"claims": claims, "tokens_in": 0, "tokens_out": 0}
    claims, ti, to = call_model(
        "You are the Researcher. Extract claims relevant to the task from "
        "the swarm's long-term memory [M#] and any update notes [U]. Keep "
        "the [M#]/[U] marker on every claim. Do not add outside facts; "
        "flag anything the memory leaves uncertain as UNCERTAIN.",
        f"Task: {state['task']}\n\nLong-term memory:\n{mem_block}\n\n"
        f"Update notes [U]:\n{state['update_text'] or '(none provided)'}")
    print("[research] claims extracted from memory"
          + (" + update" if state["update_text"] else " only"))
    return {"claims": claims, "tokens_in": ti, "tokens_out": to}


def draft(state: State):
    if state.get("crash_after_research"):
        print("[draft] SIMULATED CRASH — hard kill, no cleanup. "
              "Re-run with the same --thread-id (without the crash flag) "
              "to resume from the checkpoint.", flush=True)
        os._exit(137)
    log_node(state["thread_id"], "draft")
    if state["mock"]:
        text = ("# Mock day-3 brief\n\nBuilt from memory without "
                "re-researching:\n\n" + state["claims"] +
                "\n\nWhat to watch: Fri Dec 18 reconstitution close [M2].\n")
        return {"draft": text}
    text, ti, to = call_model(
        "You are the Editor. Write a tight brief: headline, 3-5 bullets, "
        "one 'what to watch' line. Every number must carry its [M#] or "
        "[U] marker; cut or flag UNSUPPORTED anything without one. "
        "Explicitly note which findings came from memory vs the update.",
        f"Task: {state['task']}\n\nClaims:\n{state['claims']}")
    return {"draft": text,
            "tokens_in": state.get("tokens_in", 0) + ti,
            "tokens_out": state.get("tokens_out", 0) + to}


def approval_gate(state: State):
    # Log after interrupt(): the node replays on resume, and logging
    # before the interrupt would double-count it in the evidence log.
    decision = interrupt({"draft": state["draft"],
                          "question": "Approve sending this memo?"})
    log_node(state["thread_id"], "approval_gate")
    return {"decision": decision}


def finalize(state: State):
    log_node(state["thread_id"], "finalize")
    if state["decision"] != "approve":
        print("[finalize] rejected at the gate — nothing written.")
        return {}
    os.makedirs(OUTPUTS, exist_ok=True)
    out_path = os.path.join(OUTPUTS, f"{state['thread_id']}-memo.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(state["draft"] + "\n")
    # Persist what this run concluded, with provenance, for the next day.
    with open(MEMORY_PATH, encoding="utf-8") as f:
        store = json.load(f)
    store["memories"].append({
        "date": date.today().isoformat(),
        "source": f"swarm run {state['thread_id']} (approved memo: "
                  f"outputs/{state['thread_id']}-memo.md)",
        "finding": "Day-3 brief approved; see memo for claims and markers.",
    })
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)
    cost = 0.0 if state["mock"] else estimate_cost(
        state.get("tokens_in", 0), state.get("tokens_out", 0))
    with open(RUN_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "thread_id": state["thread_id"], "mock": state["mock"],
            "task": state["task"], "approved": True,
            "tokens_in": state.get("tokens_in", 0),
            "tokens_out": state.get("tokens_out", 0),
            "cost_usd": round(cost, 6),
            "memo": f"outputs/{state['thread_id']}-memo.md"}) + "\n")
    print(f"[finalize] memo written to outputs/{state['thread_id']}-memo.md; "
          f"memory updated; run logged to runs-week2.jsonl "
          f"(cost ${cost:.4f})")
    return {}


def build_graph(checkpointer):
    g = StateGraph(State)
    g.add_node("recall", recall)
    g.add_node("research", research)
    g.add_node("draft", draft)
    g.add_node("approval_gate", approval_gate)
    g.add_node("finalize", finalize)
    g.add_edge(START, "recall")
    g.add_edge("recall", "research")
    g.add_edge("research", "draft")
    g.add_edge("draft", "approval_gate")
    g.add_edge("approval_gate", "finalize")
    g.add_edge("finalize", END)
    return g.compile(checkpointer=checkpointer)


def main():
    p = argparse.ArgumentParser(description="HPMA Week 2 LangGraph swarm")
    p.add_argument("--thread-id", required=True,
                   help="checkpoint thread; reuse it to resume the same run")
    p.add_argument("--task", default="day-3 brief on the ANT lock-up: "
                   "what the baseline said, what changed, what to watch Friday")
    p.add_argument("--update", help="optional file of new public notes [U]")
    p.add_argument("--mock", action="store_true",
                   help="no API call; proves checkpoint/memory/gate plumbing")
    p.add_argument("--crash-after-research", action="store_true",
                   help="hard-kill inside draft to test resume (first run only)")
    p.add_argument("--approve", action="store_true",
                   help="resume a paused run and approve the memo")
    p.add_argument("--reject", action="store_true",
                   help="resume a paused run and reject the memo")
    args = p.parse_args()

    config = {"configurable": {"thread_id": args.thread_id}}
    with SqliteSaver.from_conn_string(CHECKPOINT_PATH) as saver:
        app = build_graph(saver)
        if args.approve or args.reject:
            result = app.invoke(
                Command(resume="approve" if args.approve else "reject"),
                config, durability="sync")
            print("Done." if args.approve else "Rejected; run closed.")
            return
        snapshot = app.get_state(config)
        if snapshot.next:  # an interrupted run exists for this thread
            if "approval_gate" in snapshot.next or snapshot.tasks and \
                    any(t.interrupts for t in snapshot.tasks):
                print("This thread is paused at the approval gate. Draft:\n")
                print(snapshot.values.get("draft", "(no draft in state)"))
                print("\nResume with --approve to send, or --reject to discard.")
                return
            print(f"Resuming thread '{args.thread_id}' from checkpoint "
                  f"(next: {', '.join(snapshot.next)}); completed nodes "
                  "will not re-run.")
            # Clear the crash flag so the resumed draft node proceeds.
            app.update_state(config, {"crash_after_research": False},
                             as_node="research")
            result = app.invoke(None, config, durability="sync")
        else:
            update_text = ""
            if args.update:
                with open(args.update, encoding="utf-8") as f:
                    update_text = f.read()
            result = app.invoke({
                "thread_id": args.thread_id, "task": args.task,
                "update_text": update_text, "mock": args.mock,
                "crash_after_research": args.crash_after_research,
                "tokens_in": 0, "tokens_out": 0}, config, durability="sync")
        if "__interrupt__" in result:
            print("\n--- DRAFT (paused at approval gate) ---\n")
            print(result["draft"])
            print(f"\nApprove: python3 week2/swarm.py --thread-id "
                  f"{args.thread_id} --approve"
                  f"\nReject:  python3 week2/swarm.py --thread-id "
                  f"{args.thread_id} --reject")


if __name__ == "__main__":
    main()
