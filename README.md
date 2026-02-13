# Polyglot Data Export Engine
### Streaming 10 Million Rows to CSV, JSON, XML & Parquet

---

## Overview

The Polyglot Data Export Engine is a high-performance, memory-efficient backend system designed to stream extremely large datasets (10,000,000 rows) into multiple export formats:

- CSV (row-oriented)
- JSON (API-friendly structured data)
- XML (legacy enterprise compatibility)
- Apache Parquet (columnar analytics optimized)

The system ensures:

- Constant memory usage (256MB container limit)
- True streaming using async database cursors
- Format-specific serialization strategies
- Optional gzip compression
- Automated database seeding
- Performance benchmarking endpoint

This project simulates real-world export functionality seen in:

- E-commerce platforms (order exports)
- SaaS analytics dashboards
- Financial reporting systems
- Data warehouse pipelines

---

# Architecture Overview

```

Client
↓
FastAPI REST API
↓
Export Service (Strategy Pattern)
↓
Format Writers (CSV / JSON / XML / Parquet)
↓
Async PostgreSQL Cursor
↓
Streamed HTTP Response

```

---

# Tech Stack

| Layer | Technology |
|--------|------------|
| Backend | FastAPI (Python 3.11) |
| Database | PostgreSQL 13 |
| Async Driver | asyncpg |
| Parquet | Apache Arrow (pyarrow) |
| Benchmarking | psutil |
| Containerization | Docker + Docker Compose |

---

# Project Structure

```

polyglot-export-engine/
│
├── docker-compose.yml
├── Dockerfile
├── .env.example
├── requirements.txt
│
├── init-db.sh
│
├── source_code/
│   ├── main.py
│   ├── db.py
│   ├── export_service.py
│   │
│   └── writers/
│       ├── base.py
│       ├── csv_writer.py
│       ├── json_writer.py
│       ├── xml_writer.py
│       └── parquet_writer.py
│
└── README.md

````

---

# Database Schema

The system automatically creates and seeds the following table:

```sql
CREATE TABLE records (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    name VARCHAR(255) NOT NULL,
    value DECIMAL(18,4) NOT NULL,
    metadata JSONB NOT NULL
);
````

After startup:

```sql
SELECT COUNT(*) FROM records;
```

Returns:

```
10000000
```

---

# Running the Project

## Prerequisites

* Docker
* Docker Compose

---

## Create `.env` File

Create a file named `.env` in the project root:

```
DATABASE_URL=postgresql://user:password@db:5432/exports_db
PORT=8080
```

---

## Start Everything

```bash
docker-compose up --build
```

Wait approximately 2–3 minutes for the 10M row seeding process to complete.

---

## Access API

Swagger UI:

```
http://localhost:8080/docs
```

---

# API Endpoints

---

## Create Export Job

### POST `/exports`

### Request Body

```json
{
  "format": "csv",
  "columns": [
    { "source": "id", "target": "id" },
    { "source": "name", "target": "name" },
    { "source": "value", "target": "value" },
    { "source": "metadata", "target": "metadata" }
  ],
  "compression": "gzip"
}
```

### Response

```json
{
  "exportId": "uuid",
  "status": "pending"
}
```

---

## Download Export

### GET `/exports/{exportId}/download`

### Content-Type Mapping

| Format  | Content-Type             |
| ------- | ------------------------ |
| CSV     | text/csv                 |
| JSON    | application/json         |
| XML     | application/xml          |
| Parquet | application/octet-stream |

If gzip enabled:

```
Content-Encoding: gzip
```

---

## Benchmark Endpoint

### GET `/exports/benchmark`

Returns performance summary:

```json
{
  "datasetRowCount": 10000000,
  "results": [
    {
      "format": "csv",
      "durationSeconds": 42.5,
      "fileSizeBytes": 123456789,
      "peakMemoryMB": 48.2
    }
  ]
}
```

---

# Format Handling Details

---

## CSV

* Row-oriented format
* Includes header row
* JSONB metadata serialized as JSON string
* Streamed row-by-row

---

## JSON

* Single valid JSON array
* Objects streamed incrementally
* Native nested JSON preserved

---

## XML

* Root element `<records>`
* Each row represented as `<record>`
* Nested JSONB converted to nested XML elements

---

## Parquet

* Columnar storage format
* Efficient compression
* Optimized for analytics workloads
* Written using Apache Arrow
* Suitable for data warehouse ingestion

---

# Streaming Strategy

The system ensures constant memory usage using:

* PostgreSQL async cursors
* Async generators
* No in-memory dataset aggregation
* Docker container memory capped at 256MB

Verify memory usage:

```bash
docker stats
```

Memory remains stable during full 10M row exports.

---

# Design Patterns Used

Strategy Pattern

Each export format implements a `BaseWriter` interface.

This enables:

* Easy addition of new formats (Avro, ORC, etc.)
* Clean separation of serialization logic
* Extensible architecture

---

# Security Considerations

* Export IDs generated using UUID
* Column mapping validated
* No dynamic SQL concatenation
* Database credentials isolated in environment variables

---

# Performance Expectations

| Format  | Relative Size | Relative Speed |
| ------- | ------------- | -------------- |
| CSV     | Medium        | Fast           |
| JSON    | Larger        | Medium         |
| XML     | Largest       | Slowest        |
| Parquet | Smallest      | Optimized      |

---

# Requirement Verification

| Requirement           | Verification Method             |
| --------------------- | ------------------------------- |
| 10M rows seeded       | `SELECT COUNT(*) FROM records;` |
| CSV streaming         | Download and parse              |
| JSON valid array      | Parse using JSON parser         |
| XML valid structure   | Parse using XML parser          |
| Parquet valid file    | Load using pyarrow              |
| Gzip support          | Check Content-Encoding header   |
| Constant memory usage | Monitor via `docker stats`      |
| Benchmark endpoint    | GET /exports/benchmark          |

---

# Key Features

* Handles 10M rows without out-of-memory errors
* Fully containerized
* True streaming architecture
* Multi-format export support
* Built-in performance benchmarking
* Extensible writer strategy design

---

# Possible Improvements

* Persist export jobs in database
* Background export job processing
* Authentication and authorization
* Row-group optimized Parquet batching
* Fully streaming gzip compression

