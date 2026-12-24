# import the packages 
import os
import pandas as pd  
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL 

# read the password from .env
load_dotenv()
# building database address 
url = URL.create("mysql+pymysql", username="root", password = os.getenv("mysqlpassword"),
                 host = "localhost", port = 3306, database = "breach_db")
# connect to mysql
engine = create_engine(url)

# Start a list of name → SQL query pairs.
queries = {
    # Reports per year and type. Feeds the main chart and tiles.
    "by_year_type": """SELECT report_year, main_type, COUNT(*) AS reports,
                              SUM(individuals_affected) AS people_affected
                       FROM breaches GROUP BY report_year, main_type""",
    # Reports per kind of organization. Feeds the "who" chart.
    "by_entity":    """SELECT entity_type, COUNT(*) AS reports FROM breaches
                       GROUP BY entity_type ORDER BY reports DESC""",
    # Where hacked data was. Feeds the "where" chart.
    "hacking_location": """SELECT main_location, COUNT(*) AS reports FROM breaches
                           WHERE is_hacking = 1 GROUP BY main_location ORDER BY reports DESC""",
    # The 10 biggest breaches. Feeds the table.
    "top10":        """SELECT name, state, report_year, main_type, individuals_affected
                       FROM breaches ORDER BY individuals_affected DESC LIMIT 10""",
}
# for each name and qury on the list 
for name, sql in queries.items():
    # run the query in mysql 
    table = pd.read_sql(sql,engine)
    # save the answer without csv with the name 
    table.to_csv(f"data/dashboard/{name}.csv", index=False)
    # print what got saved 
    print("Saved", name, len(table), "rows")
    
