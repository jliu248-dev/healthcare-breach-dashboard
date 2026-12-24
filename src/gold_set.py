# Load os, to check if a file exists.
import os
# Load pandas.
import pandas as pd

# Which model's answers to check.
MODEL = "claude-opus-5-5"
# The name of your answer-key file.
GOLD = "data/ai/gold_root_cause.csv"

# If the answer-key file doesn't exist yet...
if not os.path.exists(GOLD):
    # Step 1: make a blank sheet of 30 random rows for YOU to label
    # Load Claude's answers.
    labels = pd.read_csv(f"data/ai/labels_{MODEL}.csv")
    # Load the tested reports.
    sample = pd.read_csv("data/ai/sample.csv")
    # Join them and pick 30 random rows.
    pick = sample.merge(labels, on="report_id").sample(30, random_state=7)
    # Add an empty column for your answer.
    pick["my_cause"] = ""
    # Save the blank sheet.
    pick[["report_id", "description", "my_cause"]].to_csv(GOLD, index=False)
    # Tell you to go fill it in.
    print("Open", GOLD, "and type a root cause in my_cause for each row. Then run this again.")
# Otherwise (you already filled it in)...
else:
    # Step 2: compare your labels to Claude's
    # Load your sheet (as text) and join it to Claude's answers.
    gold = pd.read_csv(GOLD, dtype={"my_cause": str}).merge(pd.read_csv(f"data/ai/labels_{MODEL}.csv"), on="report_id")
    # Keep only rows you actually filled in.
    gold = gold[gold["my_cause"].notna()]
    # Stop with a reminder if you haven't filled any rows in yet.
    assert len(gold) > 0, "Type your answers in the my_cause column first, then save."
    # Percent of rows where you and Claude agree.
    agree = (gold["my_cause"].str.strip() == gold["ai_cause"]).mean() * 100
    # Print that percent.
    print(f"Claude agreed with you on {agree:.0f}% of {len(gold)} rows")
    # Print the rows where you disagree.
    print(gold[gold["my_cause"].str.strip() != gold["ai_cause"]][["report_id", "my_cause", "ai_cause"]])