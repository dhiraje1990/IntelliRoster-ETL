# IntelliRoster-ETL 🏥🔄

An automated Data Engineering module that ingests messy, non-standardized shift schedules (rosters) from various clients, standardizes the schema using Apache Spark, and makes the data instantly searchable via Azure NoSQL and AI Search.

## 🛠️ Tech Stack
* **Language:** Python 3.13.x
* **Big Data Processing:** Apache Spark (PySpark), Pandas
* **Database / Storage:** Azure Cosmos DB (NoSQL), Parquet
* **Search / Retrieval:** Azure AI Search
* **DevOps / MLOps:** Docker, Docker Compose (Local Cosmos DB Emulator)

## 📋 Architecture & Workflow
1. **Mock Data Generation:** Uses Python `Faker` to generate intentionally messy roster data simulating different client formats (missing values, inconsistent date formats, malformed types).
2. **Data Standardization (PySpark):** 
   * Maps disparate client schemas to a unified target schema.
   * Utilizes PySpark ANSI-compliant expressions (`try_to_timestamp`, `try_cast`) to safely parse invalid dates and strings into `NULL` without crashing the JVM.
   * Separates records into `valid` and `invalid` (quarantine) DataFrames for data quality governance.
   * Exports standardized data to optimized `.parquet` files.
3. **Database Upsert (Cosmos DB):**
   * Connects to a local Azure Cosmos DB Linux Emulator.
   * Implements an **Idempotent Retry Pattern** with exponential backoff using deterministic IDs (`upsert_item`). This ensures the pipeline gracefully handles 429 Rate Limits / 408 Timeouts and can be restarted without generating duplicate keys.
   * Data is partitioned by `/location` to optimize read-heavy workloads.
4. **Intelligent Retrieval:** 
   * Defines an Azure AI Search Index schema over the Cosmos DB container, enabling natural language search on array `tags` and strict OData filtering on `start_datetime`.

## 🚀 How to Run Locally

### Prerequisites
* Docker and Docker Compose installed.

### Setup Environment
To ensure a fully reproducible environment avoiding local JVM/Python dependency conflicts, this project runs inside a containerized workspace alongside a local Cosmos DB emulator.

```bash
# 1. Start the Docker environment (Python 3.13, Spark, Java, Cosmos Emulator)
sudo docker compose up -d

# 2. Wait ~2 minutes for the Cosmos DB Emulator to initialize 
sudo docker logs cosmos-emulator -f
```

### 🧠 Key Engineering Decisions

Spark over Pandas: While Pandas is used for prototyping and Parquet-to-Dict conversion, PySpark is leveraged for the core transformation to ensure memory doesn't bottleneck when scaling to millions of historical shift rows.

Idempotency: The database ingestion relies strictly on .upsert_item(). If the pipeline crashes halfway through, it can safely be rerun without duplicate-key conflicts.

# 1. Generate messy client data -> /data directory
sudo docker exec -it intelli-roster-dev python generate_mock_data.py

# 2. Process & Standardize data via PySpark
sudo docker exec -it intelli-roster-dev python process_roster.py

# 3. Upsert data to Azure Cosmos DB NoSQL
sudo docker exec -it intelli-roster-dev python upload_to_cosmos.py

# 4. The Azure AI Search Integration
sudo docker exec -it intelli-roster-dev python azure_search_integration.py