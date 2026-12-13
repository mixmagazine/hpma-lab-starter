"""Week 1 three-agent research crew: Researcher -> Analyst -> Editor.

Plain SDK-style calls over HTTPS (stdlib only), no framework dependency --
the Week 1 point is the pattern and the measurement, not CrewAI plumbing.

Provider: Grok if GROK_API_KEY is set,elseif Anthropic if
ANTHROPIC_API_KEY is set, else OpenAI if
OPENAI_API_KEY is set. Keys come from the environment / .env only.

Usage (from repo root):
    python3 week1/crew.py --dry-run                 # no API call, no log entry
    python3 week1/crew.py --task "one-page brief on this week's neocloud prices" \
        --sources week1/sources.md                  # public sources you pasted in
    python3 week1/crew.py --task "..." --sources week1/sources.md --out outputs/brief.md

Guardrails baked in:
- Public data only: the Researcher works from the --sources file you give it,
  not from anything agency-related. Paste public articles/notes into it.
- Cite-or-flag: the Editor must attach a source marker to every number and
  flag any claim the sources do not support, never invent a figure.
- Every real run is logged via cost_logger.log_run (task, success, cost).
  Dry runs are never logged, so they cannot inflate the >=10-run count.
- Cost: token usage is read from the API response. Dollar cost needs your
  model's prices -- set PRICE_INPUT_PER_MTOK and PRICE_OUTPUT_PER_MTOK in
  .env; if unset, cost logs as 0.00 and the run prints a warning.
"""

import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from week1.cost_logger import log_run  # noqa: E402

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass  # env vars alone still work; python-dotenv is in requirements.txt

RESEARCHER = (
    "You are the Researcher in a three-agent crew. From the source notes "
    "provided, extract the claims relevant to the task as a numbered list. "
    "Each claim gets a source marker like [S1] naming which source note it "
    "came from. Extract only what the notes say; do not add outside facts, "
    "and mark anything the notes leave uncertain as UNCERTAIN."
)
ANALYST = (
    "You are the Analyst in a three-agent crew. Given the Researcher's "
    "numbered claims, write the analysis: what changed, why it matters, and "
    "what would change the conclusion. Keep the [S#] markers on every claim "
    "you reuse. Do not introduce numbers that are not in the claims list."
)
EDITOR = (
    "You are the Editor in a three-agent crew. Turn the Analyst's draft into "
    "a tight one-page brief: headline, 3-5 bullets, one 'what to watch' line. "
    "Hard rule: every number must carry its [S#] marker; any claim without "
    "source support must be cut or explicitly flagged as UNSUPPORTED. Never "
    "invent a figure to fill a gap."
)

def grok_api_key():
    # Accept either name: xAI's own docs use XAI_API_KEY.
    return os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY")


def call_grok(system, user):
    # xAI's API is OpenAI-compatible: /v1/chat/completions, Bearer auth,
    # system prompt as a message, choices[0].message.content in reply.
    body = {
        "model": os.environ.get("GROK_MODEL", "grok-4.3"),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    req = urllib.request.Request(
        "https://api.x.ai/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {grok_api_key()}",
            "content-type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read())
    text = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    return text, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)

def call_anthropic(system, user):
    body = {
        "model": os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
        "max_tokens": 1500,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(body).encode(),
        headers={
            "x-api-key": os.environ["ANTHROPIC_API_KEY"],
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read())
    text = "".join(b.get("text", "") for b in data.get("content", []))
    usage = data.get("usage", {})
    return text, usage.get("input_tokens", 0), usage.get("output_tokens", 0)


def call_openai(system, user):
    body = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-5"),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
            "content-type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read())
    text = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    return text, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)


def call_model(system, user):
    if grok_api_key():
        return call_grok(system, user)
    if os.environ.get("ANTHROPIC_API_KEY"):
        return call_anthropic(system, user)
    if os.environ.get("OPENAI_API_KEY"):
        return call_openai(system, user)
    raise SystemExit("Set GROK_API_KEY or ANTHROPIC_API_KEY or OPENAI_API_KEY in .env first.")


def estimate_cost(input_tokens, output_tokens):
    pin = os.environ.get("PRICE_INPUT_PER_MTOK")
    pout = os.environ.get("PRICE_OUTPUT_PER_MTOK")
    if pin is None or pout is None:
        print(
            "WARNING: PRICE_INPUT_PER_MTOK / PRICE_OUTPUT_PER_MTOK unset in "
            ".env -- logging cost as $0.00. Set them from your provider's "
            "pricing page so METRICS.md cost/task is real.",
            file=sys.stderr,
        )
        return 0.0
    return input_tokens / 1e6 * float(pin) + output_tokens / 1e6 * float(pout)


def run_crew(task, sources_text):
    total_in = total_out = 0
    claims, i, o = call_model(
        RESEARCHER, f"Task: {task}\n\nSource notes:\n{sources_text}"
    )
    total_in += i
    total_out += o
    draft, i, o = call_model(ANALYST, f"Task: {task}\n\nClaims:\n{claims}")
    total_in += i
    total_out += o
    brief, i, o = call_model(EDITOR, f"Task: {task}\n\nAnalyst draft:\n{draft}")
    total_in += i
    total_out += o
    return brief, claims, total_in, total_out


def main():
    parser = argparse.ArgumentParser(description="Week 1 research crew")
    parser.add_argument("--task", default="one-page brief on this week's neocloud prices")
    parser.add_argument("--sources", help="file of public source notes to research from")
    parser.add_argument("--out", help="write the final brief to this file")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the pipeline plan; no API call, no log entry")
    args = parser.parse_args()

    if args.dry_run:
        print("DRY RUN -- no API call, nothing logged.")
        print(f"Task: {args.task}")
        print("Pipeline: Researcher (extract cited claims from --sources) -> "
              "Analyst (synthesis, markers kept) -> Editor (one-page brief, "
              "cite-or-flag).")
        print("Provider would be: "
              + ("Grok" if grok_api_key()
                 else "Anthropic" if os.environ.get("ANTHROPIC_API_KEY")           
                 else "OpenAI" if os.environ.get("OPENAI_API_KEY")
                 else "NONE -- set GROK_API_KEY or ANTHROPIC_API_KEY or OPENAI_API_KEY in .env"))
        return

    if not args.sources:
        raise SystemExit("Give --sources <file> with public source notes pasted in.")
    with open(args.sources, encoding="utf-8") as f:
        sources_text = f.read()

    brief, claims, tok_in, tok_out = run_crew(args.task, sources_text)
    cost = estimate_cost(tok_in, tok_out)

    # Success = brief produced AND every number cited (no UNSUPPORTED flags
    # left unresolved is your call to judge; this is the mechanical floor).
    success = bool(brief.strip()) and "[S" in brief
    entry = log_run(
        task=args.task,
        success=success,
        cost_usd=cost,
        notes=f"tokens in={tok_in} out={tok_out}; "
              f"unsupported_flags={brief.count('UNSUPPORTED')}",
    )
    print(brief)
    print(f"\n--- logged: {entry}", file=sys.stderr)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(brief + "\n")


if __name__ == "__main__":
    main()
