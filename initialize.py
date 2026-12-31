from db_api import *
import pandas as pd

if create_table():

    print("table created successfully.")
    df = pd.read_csv("CountryCode-City.csv").reset_index().drop_duplicates(subset=["city"])

    items = []

    for index , row in df.iterrows():
        items.append((str(row["city"]).replace("'" , "''") , str(row["countyCode"]).replace("'" , "''")))

    if add_items(items):
        print("data added successfully.")
        print("initialization successfull.")

    else :
        print("failed to add data to table.")
        print("initialization incomplete.")
        

else :
    print("failed to create table.")
    print("initilization failed.")