# Lab: Integrating Tools for a Unified Data System

**Module:** 15 — Optimizing and Maintaining Modern Data Architectures
**Estimated Time:** 60 minutes
**Tools Required:** Docker Desktop (4 GB RAM minimum), psql or pgAdmin, a terminal/shell

---

## Overview

In this lab you will bring up a complete multi-service data stack using Docker Compose, trigger a unified Airflow pipeline that moves data between PostgreSQL, MongoDB, and Redis, and then investigate and optimize one identified bottleneck. You will also document the architecture and calculate an estimated monthly cost for the system. This lab is the operational counterpart to building — you will see how the pieces work together as a running system, not just as individual components.

---

## Learning Objectives

By completing this lab, you'll be able to:

- Start and verify a multi-service Docker Compose stack including PostgreSQL, MongoDB, Redis, and Airflow.
- Trigger and monitor an Airflow DAG that orchestrates data movement across multiple services.
- Use `EXPLAIN ANALYZE` to identify a query bottleneck and apply an optimization.
- Document a running architecture and calculate an estimated monthly cost.

---

## Setup

### Step 1: Start the full stack

```bash
# Navigate to the data directory
cd Lab-Integrating-Tools-for-a-Unified-Data-System/data

# Start all services in detached mode
docker compose up -d

# Watch service health (wait until all show "healthy")
docker compose ps
```

Wait until all services report `healthy`. This typically takes 60–90 seconds. If a service is stuck in `starting`, check its logs:

```bash
docker compose logs postgres_db
docker compose logs airflow_webserver
```

### Step 2: Initialize the PostgreSQL schema

```bash
# Run the initialization SQL against the running PostgreSQL container
docker compose exec postgres_db psql -U dbuser -d ecommerce \
  -f /docker-entrypoint-initdb.d/init.sql
```

> If the init.sql was not mounted automatically, run it manually:
> ```bash
> docker compose exec -T postgres_db psql -U dbuser -d ecommerce < init.sql
> ```

### Step 3: Initialize Airflow

```bash
# Initialize the Airflow metadata database (first run only)
docker compose exec airflow_scheduler airflow db init

# Create the admin user
docker compose exec airflow_scheduler airflow users create \
  --username admin --password admin \
  --firstname Admin --lastname User \
  --role Admin --email admin@example.com
```

### Step 4: Copy the DAG into the Airflow DAGs volume

```bash
# The pipeline_dag.py should be mounted via the volume defined in docker-compose.yml
# Verify it appears in the Airflow UI at http://localhost:8080
# Login: admin / admin
```

Open [http://localhost:8080](http://localhost:8080) and confirm the `unified_pipeline` DAG appears.

---

## Part 1: Running the Unified Pipeline

### Task 1 — Verify all services are running

```bash
docker compose ps
```

In `outputs/my_answers.md`, paste the output of `docker compose ps` and confirm all six services are listed and healthy.

### Task 2 — Inspect the PostgreSQL schema

Connect to PostgreSQL and verify the `unified` schema was created and populated:

```sql
-- Connect
\c ecommerce

-- List tables in the unified schema
\dt unified.*

-- Count rows in each table
SELECT 'customers'   AS tbl, COUNT(*) FROM unified.customers
UNION ALL
SELECT 'products',           COUNT(*) FROM unified.products
UNION ALL
SELECT 'orders',             COUNT(*) FROM unified.orders
UNION ALL
SELECT 'order_items',        COUNT(*) FROM unified.order_items;
```

### Task 3 — Trigger the Airflow DAG

In the Airflow UI ([http://localhost:8080](http://localhost:8080)):

1. Find the `unified_pipeline` DAG.
2. Toggle it to "On" (enabled).
3. Click the play button to trigger a manual run.
4. Watch the task graph. All four tasks should turn green: `extract_from_postgres` → `transform_and_load_mongo` + `cache_summary_in_redis` → `send_completion_log`.

Record: How long did each task take? (Visible in the task duration bar chart under "Run Details".)

### Task 4 — Verify MongoDB received the data

```bash
# Connect to MongoDB inside the container
docker compose exec mongo_db mongosh \
  -u mongouser -p mongopassword --authenticationDatabase admin

# In the MongoDB shell:
use analytics
db.recent_orders.find().limit(5).pretty()
db.recent_orders.countDocuments()
```

In `outputs/my_answers.md`: How many documents were inserted? What fields does each document contain?

### Task 5 — Verify Redis received the summary

```bash
docker compose exec redis redis-cli

# In the Redis CLI:
GET pipeline:summary
TTL pipeline:summary
```

In `outputs/my_answers.md`: What does the summary JSON contain? What is the TTL (in seconds)?

---

## Part 2: Optimization and Diagnosis

### Task 6 — Identify a slow query using EXPLAIN ANALYZE

Connect to PostgreSQL and run the following query with `EXPLAIN ANALYZE`:

```sql
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT c.first_name, c.last_name,
       COUNT(o.id)                           AS total_orders,
       SUM(oi.quantity * oi.unit_price)      AS lifetime_value
FROM unified.customers c
JOIN unified.orders o ON o.customer_id = c.id
JOIN unified.order_items oi ON oi.order_id = o.id
GROUP BY c.id, c.first_name, c.last_name
ORDER BY lifetime_value DESC;
```

Copy the full output into `outputs/my_answers.md`.

Answer:
- Does the plan show sequential scans or index scans?
- What is the execution time?
- Which table is the largest contributor to scan cost?

### Task 7 — Apply an optimization and re-measure

Based on your `EXPLAIN ANALYZE` output, add appropriate indexes:

```sql
CREATE INDEX CONCURRENTLY idx_unified_orders_customer_id
  ON unified.orders(customer_id);

CREATE INDEX CONCURRENTLY idx_unified_order_items_order_id
  ON unified.order_items(order_id);
```

Then re-run the same `EXPLAIN ANALYZE` query. Record the new execution time in `outputs/my_answers.md`.

Calculate: By what percentage did the execution time improve?

### Task 8 — Use AI assistance for query analysis

Copy the `EXPLAIN ANALYZE` output from Task 6 (the slow version, before indexes) and paste it into an AI assistant with the following prompt:

> *"Explain this PostgreSQL execution plan in plain English and suggest specific optimizations. Include index recommendations and any anti-patterns you see."*

In `outputs/my_answers.md`:
- What did the AI suggest? List 3 specific recommendations.
- Did the AI's index suggestions match what you implemented in Task 7?
- Did the AI suggest anything you would NOT implement in a production system, and why?

---

## Part 3: Architecture Documentation and Cost Analysis

### Task 9 — Document the architecture

Using the `architecture_reference.json` file in `data/` as a reference, write a brief architecture summary in `outputs/my_answers.md` covering:

- What role each service plays in the pipeline.
- One optimization lever for each service (your own words, not copied from the JSON).
- The backup strategy you would implement for this system, with the RPO and RTO you would target.

### Task 10 — Estimate the monthly cost

Using the cost table in the Module 15 README.md as a reference, estimate the monthly cost of running this lab stack on a cloud provider of your choice (AWS, GCP, or Azure). Use the component specs from the `docker-compose.yml` as the basis for your estimates (PostgreSQL 15, MongoDB 7, Redis 7, Airflow 2.8).

In `outputs/my_answers.md`:
- List each service, the cloud equivalent, and the estimated monthly cost.
- Total the estimate.
- Identify the single largest cost driver.
- Propose one change that would reduce monthly cost by at least 20% without changing the pipeline's functionality.

---

## Deliverables

Save your completed answers in `outputs/my_answers.md`:

- [ ] Task 1: Docker Compose service status output
- [ ] Task 2: Row count query results from PostgreSQL
- [ ] Task 3: Airflow task durations from the DAG run
- [ ] Task 4: MongoDB document count and sample document
- [ ] Task 5: Redis pipeline:summary value and TTL
- [ ] Task 6: Full EXPLAIN ANALYZE output + analysis
- [ ] Task 7: New execution time after indexes + percentage improvement
- [ ] Task 8: AI suggestions + your evaluation
- [ ] Task 9: Architecture summary with backup strategy
- [ ] Task 10: Monthly cost estimate + cost reduction proposal

---

## Stretch Goal (Optional)

**Set up a backup DAG.** Copy the nightly backup DAG from the Module 15 README.md into the Airflow DAGs volume. Modify it to back up the `unified` schema to a local `/tmp/backups/` directory instead of GCS. Trigger it manually and verify the dump file is created. Then write and run a restore test that recreates the schema in a second database called `ecommerce_restore`.
