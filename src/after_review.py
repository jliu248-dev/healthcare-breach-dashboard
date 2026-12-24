import pandas as pd
# loading reviewed misses 
misses = pd.read_csv("data/ai/misses_to_review.csv", dtype={"my_verdict": str})  # read verdicts as text, even when empty
# load the scoreboard 
scores = pd.read_csv("data/dashboard/ai_scores.csv")
# grab how many reports claude was graded on
total = int(scores.loc[scores["method"] == "Claude", "rows_scored"].iloc[0])

#count each verdict I typed 
print(misses["my_verdict"].value_counts())
# count how many times I said wrong 
label_wrong = (misses["my_verdict"].fillna("").str.strip().str.lower() == "label wrong").sum()
# accuracy before your review: right / total x 100
before = (total - len(misses))/ total * 100
# accuracy after your review: a miss where HHS's label was wrong counts as Claude being right
after = (total - len(misses) + label_wrong) / total * 100

print(f"\nClaude was graded on {total} reports and missed {len(misses)}.")
print(f"You marked {label_wrong} of those misses as 'label wrong' (HHS was wrong, not Claude).")
print(f"Accuracy before your review: {before:.1f}%")
print(f"Accuracy after your review:  {after:.1f}%")

