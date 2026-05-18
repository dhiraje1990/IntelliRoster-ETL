import os
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchFieldDataType
)

# In production, these would be in your environment variables (.env)
SEARCH_ENDPOINT = os.environ.get("SEARCH_ENDPOINT", "https://your-search-service.search.windows.net")
SEARCH_API_KEY = os.environ.get("SEARCH_API_KEY", "your-api-key")
INDEX_NAME = "roster-index"

def create_search_index():
    """
    Defines the Schema for Azure AI Search.
    SearchableField = Can be searched using natural language (e.g., "Nurse")
    SimpleField = Used for exact filtering and sorting (e.g., dates)
    """
    print("Defining Azure AI Search Index Schema...")
    index_client = SearchIndexClient(endpoint=SEARCH_ENDPOINT, credential=AzureKeyCredential(SEARCH_API_KEY))

    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SimpleField(name="employee_id", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="role", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchableField(name="location", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="tags", type=SearchFieldDataType.Collection(SearchFieldDataType.String), filterable=True),
        SimpleField(name="start_datetime", type=SearchFieldDataType.String, filterable=True, sortable=True),
        SimpleField(name="end_datetime", type=SearchFieldDataType.String, filterable=True, sortable=True)
    ]

    index = SearchIndex(name=INDEX_NAME, fields=fields)
    
    # Creates the index in the cloud
    # index_client.create_or_update_index(index)
    print("✅ Index schema defined successfully.")

def search_roster(query_text, filter_clause=None):
    """
    Executes a natural language search against the roster.
    """
    print(f"\n🔍 Searching for: '{query_text}'")
    if filter_clause:
        print(f"   Filtering by: {filter_clause}")

    search_client = SearchClient(endpoint=SEARCH_ENDPOINT, index_name=INDEX_NAME, credential=AzureKeyCredential(SEARCH_API_KEY))

    # Example of what the SDK call looks like:
    """
    results = search_client.search(
        search_text=query_text,
        filter=filter_clause,
        select=["employee_id", "role", "start_datetime", "tags"],
        top=5 # Only get top 5 results
    )
    
    for result in results:
        print(f"Found: {result['employee_id']} - {result['role']} (Tags: {result['tags']})")
    """
    print("✅ Search query formulated successfully.")

def main():
    # 1. Create the index schema
    create_search_index()

    # 2. Example Query 1: Natural Language Search
    search_roster(query_text="Night shift Forklift operator")

    # 3. Example Query 2: Search + Strict OData Filtering (e.g., Manager needs someone urgently for today)
    search_roster(
        query_text="CPR cert",
        filter_clause="start_datetime ge '2026-05-18T00:00:00' and location eq 'Client A - Main Hospital'"
    )

if __name__ == "__main__":
    main()