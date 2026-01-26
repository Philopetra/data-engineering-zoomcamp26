#!/usr/bin/env python
# coding: utf-8

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# Defined based on LPEP Data Dictionary 
dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64",
    "trip_type": "Int64",      # Street-hail or Dispatch 
    "ehail_fee": "float64",
}

# The pool of possible date columns across different taxi types
potential_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "lpep_pickup_datetime",   # Meter engagement time 
    "lpep_dropoff_datetime"   # Meter disengagement time 
]

@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL user')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
@click.option('--year', default=2020, type=int, help='Year of the data')
@click.option('--month', default=1, type=int, help='Month of the data')
@click.option('--cab-color', default='yellow', help='Color of the Taxi cab, Yellow or Green')
@click.option('--target-table', default='yellow_taxi_data', help='Target table name')
@click.option('--chunksize', default=100000, type=int, help='Chunk size for reading CSV')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, cab_color, chunksize):
    """Ingest NYC taxi data into PostgreSQL database."""
    
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/'
    url = f'{prefix}/{cab_color}/{cab_color}_tripdata_{year}-{month:02d}.csv.gz'

    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    # --- DYNAMIC HEADER CHECK ---
    # Read only the first row to see which columns exist in the remote file
    header = pd.read_csv(url, nrows=0)
    actual_parse_dates = [col for col in potential_dates if col in header.columns]
    
    # Optional: Filter dtype dict to only include keys present in the file
    # This prevents errors if a file is missing a column entirely
    actual_dtype = {k: v for k, v in dtype.items() if k in header.columns}

    df_iter = pd.read_csv(
        url,
        dtype=actual_dtype,
        parse_dates=actual_parse_dates,
        iterator=True,
        chunksize=chunksize,
    )

    first = True
    for df_chunk in tqdm(df_iter):
        if first:
            # Create the table schema (replaces existing table)
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists='replace'
            )
            first = False

        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists='append'
        )

if __name__ == '__main__':
    run()