import uuid
import time
import pandas as pd
import urllib3
from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos.exceptions import CosmosHttpResponseError

# Suppress insecure request warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ENDPOINT = "https://cosmos-emulator:8081"
KEY = "C2y6yDjf5/R+ob0N8A7Cgv30VRDJIWEHLM+4QDU5DE2nQ9nDuVTqobD4b8mGGyPMbIZnqyMsEcaGQy67XIw/Jw=="

def main():
    print("Connecting to local Cosmos DB Emulator...")
    client = CosmosClient(ENDPOINT, credential=KEY, connection_verify=False)

    print("Creating Database 'IntelliRosterDB'...")
    database = client.create_database_if_not_exists(id="IntelliRosterDB")

    print("Creating Container 'Shifts'...")
    container = database.create_container_if_not_exists(
        id="Shifts",
        partition_key=PartitionKey(path="/location"),
        offer_throughput=400
    )

    print("Loading standardized parquet data...")
    df = pd.read_parquet("data/standardized_roster.parquet")

    df['start_datetime'] = df['start_datetime'].dt.strftime('%Y-%m-%dT%H:%M:%S')
    df['end_datetime'] = df['end_datetime'].dt.strftime('%Y-%m-%dT%H:%M:%S')
    df['id'] = [str(uuid.uuid4()) for _ in range(len(df))]
    df['tags'] = df['tags'].apply(lambda x: x if isinstance(x, list) else [])

    sample_df = df.head(500)
    records = sample_df.to_dict(orient='records')

    print(f"Uploading {len(records)} documents to Cosmos DB with Retry Logic...")
    
    for i, doc in enumerate(records):
        max_retries = 3
        for attempt in range(max_retries):
            try:
                container.upsert_item(doc)
                break  # If successful, break out of the retry loop
            except CosmosHttpResponseError as e:
                if attempt < max_retries - 1:
                    # Transient error or timeout, wait a second and try again
                    time.sleep(1)
                else:
                    print(f"Failed to insert doc {doc['id']} after {max_retries} attempts. Error: {e.status_code}")
        
        # Print progress every 50 records
        if (i + 1) % 50 == 0:
            print(f"Uploaded {i + 1} records...")
            
        # Give the heavy local emulator a 10ms breather between requests
        time.sleep(0.01) 

    print("✅ Upload complete! The roster is now queryable in NoSQL.")

if __name__ == "__main__":
    main()