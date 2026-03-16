import pandas as pd
import json
import boto3
from botocore.exceptions import NoCredentialsError

# --- CONFIGURATION ---
# We will use local files for the Extract phase, and save a local Parquet file.
CSV_FILE = 'expenses.csv'
JSON_FILE = 'users.json'
OUTPUT_PARQUET = 'cleaned_expenses.parquet'

# AWS S3 Configuration (You will need to add your bucket name later)
S3_BUCKET_NAME = 'ajeet-de-project-bucket-2026' 
S3_FILE_NAME = 'processed_data/cleaned_expenses.parquet'

def extract_data():
    print("Starting Extraction...")
    # 1. Extract CSV Data
    df_expenses = pd.read_csv(CSV_FILE)
    
    # 2. Extract JSON Data
    with open(JSON_FILE, 'r') as file:
        users_data = json.load(file)
    df_users = pd.DataFrame(users_data)
    
    return df_expenses, df_users

def transform_data(df_expenses, df_users):
    print("Starting Transformation...")
    
    # 1. Handle Missing Values: Drop rows where the 'amount' is missing
    df_expenses = df_expenses.dropna(subset=['amount'])
    
    # 2. Standardize Data: Make all currency text UPPERCASE
    df_expenses['currency'] = df_expenses['currency'].str.upper()
    
    # 3. Join Data: Merge the expenses table with the users table based on 'user_id'
    df_merged = pd.merge(df_expenses, df_users, on='user_id', how='left')
    
    return df_merged

def load_data_locally_and_to_cloud(df_transformed):
    print("Starting Load Process...")
    
    # 1. Load locally as a Parquet file
    df_transformed.to_parquet(OUTPUT_PARQUET, index=False)
    print(f"Data saved locally as {OUTPUT_PARQUET}")
    
    # 2. Load to AWS S3 (Cloud Storage)
    s3_client = boto3.client(
        's3',
    )
    try:
        s3_client.upload_file(OUTPUT_PARQUET, S3_BUCKET_NAME, S3_FILE_NAME)
        print(f"Success! File uploaded to S3 bucket: {S3_BUCKET_NAME}")
    except FileNotFoundError:
        print("The file was not found locally.")
    except NoCredentialsError:
        print("AWS credentials not available. Skipping S3 upload for now.")

# --- RUN THE PIPELINE ---
if __name__ == "__main__":
    # E: Extract
    raw_expenses, raw_users = extract_data()
    
    # T: Transform
    cleaned_data = transform_data(raw_expenses, raw_users)
    
    # L: Load
    load_data_locally_and_to_cloud(cleaned_data)
    
    
    print("ETL Pipeline execution completed!")