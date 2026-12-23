import json
import os
import pandas as pd
import anthropic
from dotenv import load_dotenv

load_dotenv()                      # puts ANTHROPIC_API_KEY from .env into the environment
client = anthropic.Anthropic()     # ★ finds the key by itself

MODEL = "claude-opus-5-5"          # try "claude-haiku-5-5" later to compare
LIMIT = None                         # Session 5: 10 rows. Session 6: change to None for all rows.

TYPES = ["Hacking/IT Incident", "Unauthorized Access/Disclosure", "Theft",
         "Loss", "Improper Disposal", "Other"]
CAUSES = ["Ransomware", "Phishing or email compromise", "Other hacking",
          "Lost or stolen device", "Employee or insider snooping",
          "Mailing or sending mistake", "Exposed or misconfigured system",
          "Paper records", "Unknown"]
PRICE = {"claude-opus-5-5": (4.00, 20.00), "claude-haiku-5-5": (0.10, 0.50)}  # $ per million tokens (in, out)

SYSTEM = (
    "You read short summaries of US healthcare data breaches written by the "
    "HHS Office for Civil Rights. Classify each one using only what the summary says. "
    "If the summary does not make the type clear, pick 'Other' and say low confidence."
)

SCHEMA = {
    "type": "object",
    "properties": {
        "breach_type": {"type": "string", "enum": TYPES},
        "root_cause":  {"type": "string", "enum": CAUSES},
        "confidence":  {"type": "string", "enum": ["low", "medium", "high"]},
        "reason":      {"type": "string"},
    },
    "required": ["breach_type", "root_cause", "confidence", "reason"],
    "additionalProperties": False,
}

def ask_claude(summary):
    extra = {}
    if "haiku" not in MODEL:
        extra["fallbacks"] = "default"       # if Opus declines, the API retries on a backup model
        extra["betas"] = ["server-side-fallback-2026-07-01"]  # fallbacks only work with this beta turned on
    response = client.beta.messages.create(
        model = MODEL,
        max_tokens = 4000,
        system = SYSTEM,
        messages=[{"role": "user", "content": "Breach summary:\n" + summary}],
        output_config = {"effort": "low",
                         "format": {"type": "json_schema", "schema": SCHEMA}},
        **extra,                             # adds the fallback settings when MODEL is Opus
    )
    row = {"model_used": response.model,
           "input_tokens": response.usage.input_tokens,
           "output_tokens": response.usage.output_tokens}
    if response.stop_reason == "refusal":
        row.update(ai_type="REFUSED", ai_cause="", confidence="", reason= "")
        return row
    text = next(b.text for b in response.content if b.type == "text")
    answer = json.loads(text)
    row.update(ai_type=answer["breach_type"], ai_cause=answer["root_cause"],
               confidence=answer["confidence"], reason = answer["reason"])
    return row

sample = pd.read_csv("data/ai/sample.csv")
out_file = f"data/ai/labels_{MODEL}.csv"

done_ids = set()
if os.path.exists(out_file):                 # skip rows already paid for
    done_ids = set(pd.read_csv(out_file)["report_id"])

todo = sample[~sample["report_id"].isin(done_ids)]
if LIMIT is not None:
    todo = todo.head(LIMIT)
print(f"Already done: {len(done_ids)}. Asking Claude about {len(todo)} more...")


for i, rec in enumerate(todo.itertuples(), start=1):
    try:
        result = ask_claude(rec.description)
    except anthropic.APIError as e:
        print("skipped report", rec.report_id, "because:", e)
        continue
    result["report_id"] = rec.report_id
    pd.DataFrame([result]).to_csv(out_file, mode="a", index = False,
                                  header = not os.path.exists(out_file))  # save after EVERY row
    print(i, rec.main_type, "->", result["ai_type"], f"({result['confidence']})")

labels = pd.read_csv(out_file)
p_in, p_out = PRICE[MODEL]
cost = labels["input_tokens"].sum() / 1e6 * p_in + labels["output_tokens"].sum() / 1e6 * p_out
print(f"Rows labeled so far: {len(labels)}. Estimated cost so far: ${cost:.2f}")
