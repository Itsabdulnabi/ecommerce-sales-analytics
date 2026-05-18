import pandas as pd
from glob import glob
import os

files = glob("raw_data/*.csv")
print(files)

all_data = []

for file in files:

    filename = os.path.basename(file)

    parts = filename.split("_")

    platform = parts[0]
    year = parts[1]
    month = parts[2].replace(".csv", "")
    print(f"\nProcessing File: {filename}")

    df = pd.read_csv(file)

    df.columns = df.columns.str.strip()

    df.columns = df.columns.str.lower()

    df.columns = df.columns.str.replace(" ","_")

    print(df.columns)

    if platform == "flipkart":

     df = df.rename(columns={
        "txn_id": "order_id",
        "views": "impressions",
        "ad_clicks": "clicks",
        "sales": "revenue",
        "status": "order_status"
      })

    elif platform == "myntra":
     df= df.rename(columns={
        "id": "order_id",
        "visits": "impressions",
        "total_clicks": "clicks",
        "total_revenue": "revenue",
        "delivery_status": "order_status"
    })
     
    mapping_df = pd.read_excel("Mapping/Mapping.xlsx", sheet_name= platform)
    mapping_df.columns = mapping_df.columns.str.strip()
    mapping_df.columns = mapping_df.columns.str.lower()
    mapping_df.columns = mapping_df.columns.str.replace(" ","_")
    df["order_id"] = df["order_id"].str.strip()
    mapping_df["order_id"] = mapping_df["order_id"].str.strip()
    mapping_df.head()

    

    df= pd.merge( 
      df,
      mapping_df,
      on= "order_id",
      how="left")
 

    df["platform"] = platform
    df["year"] = year
    df["month"] = month

    print(df.columns)

    all_data.append(df)

final_df = pd.concat(all_data, ignore_index=True)


# Print final output
print("\nFINAL DATASET\n")

print(final_df.head())

print("\nFINAL SHAPE\n")

print(final_df.shape)

final_df.to_csv("output/final_dataset.csv", index = False)

from sqlalchemy import create_engine

# PostgreSQL connection
engine = create_engine(
    "postgresql://postgres:Mustakim%40786@localhost:5432/ecommerce_db"
)

# Load dataframe into PostgreSQL
final_df.to_sql(
    "ecommerce_sales",
    engine,
    if_exists="replace",
    index=False
)

print("Data Loaded Successfully into PostgreSQL")

