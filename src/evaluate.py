# Load pandas for tables.
import pandas as pd
# Load textwrap, which splits long sentences into short lines.
import textwrap
# Load 4 grading tools from scikit-learn.
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score

# Let printed tables be wide, so nothing gets cut off.
pd.set_option("display.width", 250)
# Show up to 20 columns when printing.
pd.set_option("display.max_columns", 20)

# Which model's answers we're grading.
MODEL = "claude-opus-5-5"
# The 6 breach types, in a fixed order.
TYPES = ["Hacking/IT Incident", "Unauthorized Access/Disclosure", "Theft",
         "Loss", "Improper Disposal", "Other"]
# Short names, only for printing, so tables fit in a narrow terminal.
SHORT = {"Hacking/IT Incident": "Hacking", "Unauthorized Access/Disclosure": "Unauth access",
         "Theft": "Theft", "Loss": "Loss", "Improper Disposal": "Disposal", "Other": "Other",
         "macro avg": "Average", "weighted avg": "Weighted avg"}

# Load the reports we tested (with HHS's real answer).
sample = pd.read_csv("data/ai/sample.csv")
# Load Claude's answers.
labels = pd.read_csv(f"data/ai/labels_{MODEL}.csv")
# ★ Join them by report_id, so each row has both answers.
df = sample.merge(labels, on="report_id")
# Drop any rows Claude refused to answer.
df = df[df["ai_type"] != "REFUSED"]

# Start a mini-function called keyword_guess: our dumb opponent.
def keyword_guess(text):
    """A dumb rule-based guesser. If Claude can't beat this, Claude isn't adding much."""
    # Make the summary all lowercase, so "Hack" and "hack" match.
    t = text.lower()
    # If any hacking word shows up...
    if any(w in t for w in ["hack", "ransomware", "malware", "phishing", "cyber", "threat actor"]):
        # ...guess Hacking.
        return "Hacking/IT Incident"
    # If it mentions stealing...
    if any(w in t for w in ["stole", "theft"]):
        # ...guess Theft.
        return "Theft"
    # If it mentions throwing things away...
    if any(w in t for w in ["dispos", "discard", "dumpster", "shred"]):
        # ...guess Improper Disposal.
        return "Improper Disposal"
    # If it mentions losing something...
    if any(w in t for w in ["lost", "loss", "misplaced"]):
        # ...guess Loss.
        return "Loss"
    # if it mentions someone seeing data
    if any(w in t for w in ["unauthorized", "impermissib", "mailed", "wrong", "without a job"]):
        #guess aunauthorized access 
        return "Unauthorized Access/Disclosure"
    # if nothing gets matched guess other 
    return "Other"

# run keyword_guess on every summary and save the guesses
df["keyword_type"]=df["description"].apply(keyword_guess)

#do the next three lines once for claude and once for the keywords 
for name, col in (["Claude", "ai_type"], ["keyword rules", "keyword_type"]):
    # print a header with the name 
    print(f"\n===== {name} =====")
    # print accuracy/ percent of right answers 
    print("Accuracy:", round(accuracy_score(df["main_type"], df[col]) * 100, 1), "%")
    # prints the report card for each type (recall, and F1)
    # output_dict=True gives the numbers back as a dictionary instead of plain text, so we can rename them
    report = classification_report(df["main_type"], df[col], labels = TYPES, zero_division=0, output_dict=True)
    report.pop("accuracy", None)     # accuracy is one number, not a row; it's already printed above
    # turn it into a table: one row per type, one column per score
    report = pd.DataFrame(report).T
    # plain-English column names, kept short so each row fits on one line
    report = report.rename(columns={
        "precision": "Right when says it",
        "recall":    "Cases caught",
        "f1-score":  "Overall",
        "support":   "Reports",
    }, index=SHORT)
    report["Reports"] = report["Reports"].astype(int)   # 29 instead of 29.0
    print(report.round(2))
# print the title for the grid 
print("\nConfusion Matrix for Claude (rows = HHS label, columns = Claude's guess):")
# build confusion matrix: Right answer vs Claudes guess
cm = pd.DataFrame(confusion_matrix(df["main_type"], df["ai_type"], labels=TYPES), 
    index= TYPES, columns= TYPES) 
# print the grid with short names (the saved CSV below keeps the full names)
print(cm.rename(index=SHORT, columns=SHORT))
# save the grid to the dashboard, 
cm.to_csv("data/dashboard/confusion_matrix.csv")


#building the scoreboard table 
summary = pd.DataFrame({
    #row names: Which are the claude and keyword rules 
    "method": ["Claude", "Keyword rules"],
    # how accurate each one is
    "accuracy_pct": [round(accuracy_score(df["main_type"], df[c])* 100,1) for c in ["ai_type", "keyword_type"]], 
    # each ones macro f1 (fairscore across all types). 
    "macro_f1": [round(f1_score(df["main_type"], df[c], labels = TYPES, average = "macro", zero_division = 0), 2)
                 for c in ["ai_type", "keyword_type"]], 
    #how many reports were graded 
    "rows_scored" : [len(df), len(df)], 
})
# Saving the scoreboard for the dashboard
summary.to_csv("data/dashboard/ai_scores.csv", index = False)

# keep only the ones that claude got wrong 
misses = df[df["ai_type"] != df["main_type"]].copy()
# print how many Claude missed, then each miss: real type, Claude's guess, and its reason
print(f"\nClaude missed {len(misses)} of {len(df)} reports:")
for m in misses.itertuples():
    print(f"\nReport {m.report_id}: HHS said {SHORT[m.main_type]}, Claude said {SHORT[m.ai_type]} ({m.confidence})")
    print(textwrap.fill("Why: " + m.reason, width=70))   # wrap long reasons at 70 characters
# add an empty column for your verdict
misses["my_verdict"] = ""
# save those misses to a file for your review
misses[["report_id", "main_type", "ai_type", "confidence", "reason", "description", "my_verdict"]] \
    .to_csv("data/ai/misses_to_review.csv", index=False)
# prints how many misses there are
print("\nMisses saved for you to review:", len(misses))

