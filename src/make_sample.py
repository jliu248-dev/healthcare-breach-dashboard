import pandas as pd 
TYPES = ["Hacking/IT Incident", "Unauthorized Access/Disclosure", "Theft", "Loss", "Improper Disposal", "Other"]
# up to 50 reports per type, so small types will get tested too
PER_TYPE = 50       
df = pd.read_csv("data/clean/breaches_clean.csv")

usable = df[df["has_description"] & ~df["is_multi_type"] & df["main_type"].isin(TYPES)]
print("Usable reports (has summary, one type only):", len(usable))
print("Left out because they list several types:", int(df["is_multi_type"].sum()))

shuffled = usable.sample(frac=1, random_state=42)   #shuffle; random_state = same order every run 
sample = shuffled.groupby("main_type").head(PER_TYPE) #first 50 of each type 
sample = sample[["report_id","report_year", "main_type", "description"]]
sample.to_csv("data/ai/sample.csv", index=False)
print(sample["main_type"].value_counts())
print("sample size:", len(sample))
