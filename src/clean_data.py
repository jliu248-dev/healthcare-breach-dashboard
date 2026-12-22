#Loads pandas. 
import pandas as pd 


#save the two file paths in named boxes (variables), so each path is typed 
#only once 
RAW = "data/raw/breaches.csv"
CLEAN = "data/clean/breaches_clean.csv"

#Reading the new file which goes into the table df
df = pd.read_csv(RAW)
#prints how many rows it came in so you can compare with how many rows go out 
print("Rows read:", len(df))

#removes any row that is a exact copy of one another 
df = df.drop_duplicates()
#turn the data text like 2024-01-01 into a date format that python can do math with 
#anything that is unreadable will become blank instead of crashing the program
df["submission_date"] = pd.to_datetime(df["submission_date"], errors="coerce")
#pulls out the year into a new column called report_year. That's the year it was promoted.
#the dashboards year chart and slider uses it 
df["report_year"] = df["submission_date"].dt.year

#fills empty breach types with "Unknown" and trims the extra spaces 
df["breach_type"] = df["breach_type"].fillna("Unknown").str.strip()
#makes a true or false column: True if the type has a comma meaning the report 
#lists more than one type. These get left out of the AI test 
df["is_multi_type"] = df["breach_type"].str.contains(",")
#splits the type comma and keeps the first part as main_type the dashboard colors its bar by its column 
df["main_type"] = df["breach_type"].str.split(",").str[0].str.strip()
#make a true or false column thats true whenever the listed type is hacking 
#the hacking share kpi and the "where the data was chart" uses it
df["is_hacking"] = df["breach_type"].str.contains("Hacking")
# Same trick for location: fill blanks with "Unknown", split at commas, keep the
# first one, as main_location.
df["main_location"]=df["breach_location"].fillna("Unknown").str.split(",").str[0].str.strip()
#fills empty summaries with "" (no text) and trims spaces so the blank really means 
# blank
df["description"] = df["description"].fillna("").str.strip()
#true/false: does this report have a summary? the next ai step only uses rows where this is true 
df["has_description"] = df["description"] != ""

#adds a id numner 1,2,3 and so on, as the first column, ai matches up the reports by id 
df.insert(0, "report_id", range(1, len(df) + 1))

#safety check: the script stops with an error if anything is false 
#check: every id is different. If not, stop 
assert df["report_id"].is_unique
#check: every row got a year. If any data failed to convert, stop and print that message 
assert df["report_year"].notnull().all(), "some dates did not convert"
#check: no report got a negative number of people affected 
assert (df["individuals_affected"].dropna()>= 0).all()

#saves the clean table as a new csv. the raw file is never changed
df.to_csv(CLEAN, index=False)
#prints how many rows were saved, and where 
print("Saved", len(df), "rows to", CLEAN)
#prints the number count of each main_type, as the final santity check 
print(df["main_type"].value_counts())





