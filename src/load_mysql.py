# import os 
import os
# import pandas 
import pandas as pd
#loads tools that reads your .env file
from dotenv import load_dotenv
#load two sqlalchemy tools: One for the database and one opens the connection 
from sqlalchemy import create_engine, URL 
#reads the .env, so the mysql password and API key become available 
load_dotenv()
#builds the database address pice by piece: The kind and the driver of the database
# (mysql+pymysql), your username (root), your password (pulled from .env), where
# it lives (localhost, meaning your Mac), MySQL's usual door number (3306), and
# which database (breach_db).
url = URL.create(
    "mysql+pymysql",
    username="root",
    password=os.getenv("mysqlpassword"),
    host="localhost",
    port=3306,
    database="breach_db",
)

#opens the connection, named engine. Anything that talks to mysql uses it 
engine = create_engine(url)
#reads the data clean from csv from session 3
df = pd.read_csv("data/clean/breaches_clean.csv")
#copies the whole table into MYSQL as a table named breaches if one already exsits
#its replaced so it can return safely 
df.to_sql("breaches", engine, if_exists="replace", index=False)
#prints how many rows were loaded 
print("Loaded", len(df), "rows into breaches")

#Asks mysql to count the rows in its new table and brings the answer back to the small 
## table 
check = pd.read_sql("SELECT COUNT(*) AS n FROM breaches", engine)
#run sql and get the dataframe 
#prints the count it should match the "Loaded" line above if it does then it worked
print(check)
