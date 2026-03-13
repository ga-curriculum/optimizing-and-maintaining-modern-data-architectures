# Lab Solution: Integrating Tools for a Unified Data System

**SOLUTION FILE — Instructor Reference Only**
**Module 15 — Optimizing and Maintaining Modern Data Architectures**
**Database Management with AI Integration | General Assembly**

---

## Task 1 — Docker Compose Service Status

Expected output (all services healthy after ~90 seconds):

```
NAME                    IMAGE                    STATUS
mod15_airflow_scheduler apache/airflow:2.8.0     Up (healthy)
mod15_airflow_webserver apache/airflow:2.8.0     Up (healthy)
mod15_mongo             mongo:7                  Up (healthy)
mod15_postgres          postgres:15              Up (healthy)
mod15_redis             redis:7-alpine           Up (healthy)
```

**Common issues:**
- `mod15_airflow_webserver` stuck in "starting": Airflow needs `db init` first. Run:
  ```bash
  docker compose exec airflow_scheduler airflow db init
  ```
- `mod15_mongo` stays unhealthy: mongosh may not be in PATH inside the container. Test with `docker compose exec mongo_db mongosh --eval "db.adminCommand('ping')"`.

---

## Task 2 — PostgreSQL Schema Verification

```sql
SELECT 'customers'  AS tbl, COUNT(*) FROM unified.customers
UNION ALL
SELECT 'products',          COUNT(*) FROM unified.products
UNION ALL
SELECT 'orders',            COUNT(*) FROM unified.orders
UNION ALL
SELECT 'order_items',       COUNT(*) FROM unified.order_items;
```

**Expected output:**

```
tbl          | count
-------------|------
customers    |    10
products     |    15
orders       |    25
order_items  |    50
```

---

## Task 3 — Airflow DAG Run Durations

Typical durations for the lab dataset (25 rows):

| Task | Typical Duration |
|------|-----------------|
| extract_from_postgres | 0.5–2 seconds |
| transform_and_load_mongo | 1–3 seconds |
| cache_summary_in_redis | < 1 second |
| send_completion_log | < 0.5 seconds |

`transform_and_load_mongo` is typically the slowest because it involves a network round-trip to MongoDB, document construction, and an `insert_many` operation.

---

## Task 4 — MongoDB Verification

```bash
docker compose exec mongo_db mongosh \
  -u mongouser -p mongopassword --authenticationDatabase admin

use analytics
db.recent_orders.find().limit(5).pretty()
db.recent_orders.countDocuments()
```

**Expected:** Documents equal to the number of orders with `order_date >= NOW() - INTERVAL '7 days'`. With the seed data as written (25 orders spanning various dates), typically 5–15 documents depending on the current date.

Each document contains:
- `_id` (ObjectId — added by MongoDB)
- `order_id`, `customer_id`, `status`, `total_amount`, `order_date`
- `processed_at` (timestamp added during transformation)
- `pipeline` field (`"unified_pipeline_v1"`)

---

## Task 5 — Redis Verification

```bash
docker compose exec redis redis-cli
GET pipeline:summary
TTL pipeline:summary
```

**Expected GET output:**
```json
{"total_orders": 12, "pipeline": "unified_pipeline_v1", "updated_at": "2025-03-15 10:30:45.123456", "dag_run_id": "manual__2025-03-15T10:30:44+00:00"}
```

**TTL:** Between 1 and 3600 seconds (set to 3600 at insertion; decrements each second).

---

## Task 6 — EXPLAIN ANALYZE (Before Optimization)

With the seed dataset (25 orders, 50 order_items, 10 customers), the plan will typically show:

```
Sort  (cost=...) (actual time=X..Y rows=10 loops=1)
  Sort Key: (sum(...)) DESC
  ->  HashAggregate  ...
        ->  Hash Join  ...
              ->  Seq Scan on order_items oi  ...
              ->  Hash  ...
                    ->  Hash Join  ...
                          ->  Seq Scan on orders o  ...
                          ->  Hash  ...
                                ->  Seq Scan on customers c  ...
```

**Analysis:**
- The plan shows three sequential scans — expected for a small dataset with no indexes on the foreign keys.
- Execution time on the seed data is typically 1–5 ms (the dataset is small; sequential scans are not costly at this scale).
- `order_items` is the largest table (50 rows) and contributes the most to scan cost.

**Instructor note:** With only 50 rows in order_items, the improvement from adding indexes will be small. Explain to students that the index improvement scales with data volume — on a table with 1 million rows, the difference would be orders of magnitude. The lesson is in the methodology, not the benchmark numbers.

---

## Task 7 — After Optimization

```sql
CREATE INDEX CONCURRENTLY idx_unified_orders_customer_id
  ON unified.orders(customer_id);

CREATE INDEX CONCURRENTLY idx_unified_order_items_order_id
  ON unified.order_items(order_id);
```

After index creation, the plan typically changes to:

```
Sort  ...
  ->  HashAggregate  ...
        ->  Hash Join  ...
              ->  Index Scan using idx_unified_order_items_order_id on order_items oi ...
              ->  Hash  ...
                    ->  Hash Join  ...
                          ->  Index Scan using idx_unified_orders_customer_id on orders o ...
```

With the small seed dataset, execution time improvement may be minimal or zero (sequential scan on 50 rows is already fast). Students should note the plan change from `Seq Scan` to `Index Scan` as the indicator of success — on a larger dataset, this would produce a significant speedup.

**Percentage improvement (small dataset):** May be near 0%. Discuss why: the optimizer may still choose Seq Scan for very small tables because the overhead of index lookup is not worth it. This is correct behavior.

---

## Task 8 — AI-Assisted Query Analysis

**Model answers for AI suggestions (typical results):**

1. "Add an index on `orders.customer_id` to avoid a sequential scan during the JOIN."
2. "Add an index on `order_items.order_id` for the same reason."
3. "Consider a covering index on `order_items(order_id, quantity, unit_price)` to allow index-only scans."

The first two suggestions should match what students implemented in Task 7. The covering index suggestion is a valid follow-up optimization worth discussing.

**A suggestion students might NOT implement:**
- "Denormalize the `lifetime_value` calculation into a materialized column on the customers table" — this trades write complexity for read performance. Valid in some cases, but adds ongoing maintenance overhead and may introduce stale data if not managed with triggers or scheduled updates.

---

## Task 9 — Architecture Summary

**Model answer:**

| Service | Role |
|---------|------|
| PostgreSQL | Operational source of truth; stores transactional records; hosts Airflow metadata database |
| MongoDB | Downstream analytics store; holds enriched, processed order documents from the pipeline |
| Redis | Hot cache for pipeline summary; reduces repeated polling of PostgreSQL by downstream consumers |
| Airflow | Orchestrator; manages task sequence, scheduling, retries, and observability of the full pipeline |

**Backup strategy model answer:**
- RPO: 1 hour (pipeline runs hourly; data loss beyond one run is acceptable for this analytics use case)
- RTO: 4 hours (restore from latest pg_dump + replay MongoDB from mongodump; analytics availability is non-critical)
- PostgreSQL: WAL archiving to S3 for PITR; nightly pg_dump as safety net
- MongoDB: nightly mongodump; Atlas automated backups if using Atlas

---

## Task 10 — Monthly Cost Estimate

**Model answer (AWS, US East 1, March 2025 pricing — approximate):**

| Component | Cloud Equivalent | Spec | Estimated Monthly Cost |
|-----------|-----------------|------|----------------------|
| PostgreSQL | RDS db.t3.medium | 2 vCPU, 4 GB RAM, 100 GB gp3 | ~$65 |
| MongoDB | Atlas M10 | 2 vCPU, 2 GB RAM | ~$58 |
| Redis | ElastiCache cache.t3.micro | 1 vCPU, 0.5 GB | ~$15 |
| Airflow | Self-hosted on t3.medium | 2 vCPU, 4 GB | ~$30 (EC2 only) |
| Storage (backups) | S3 Standard, 50 GB/month | 50 GB | ~$1 |
| **Total** | | | **~$169/month** |

**Largest cost driver:** PostgreSQL RDS instance.

**20% cost reduction:** Switch PostgreSQL RDS to Aurora Serverless v2 — scales to zero during off-hours (e.g., overnight for a lab environment), reducing compute cost by ~40%. Alternatively, use RDS db.t3.micro for a lab-size dataset (~$15/month vs $65/month).

---

## Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `psycopg2.OperationalError: could not connect to server` | Airflow started before PostgreSQL was healthy | Wait for healthcheck to pass; check `depends_on: postgres_db: condition: service_healthy` |
| `pymongo.errors.ServerSelectionTimeoutError` | MongoDB container not yet ready | Add `start_period: 30s` to healthcheck; wait for "healthy" status |
| `airflow: command not found` in exec | Running exec against wrong container | Use `docker compose exec airflow_scheduler airflow ...` |
| `FATAL: database "ecommerce" does not exist` | init.sql did not run automatically | Run: `docker compose exec -T postgres_db psql -U dbuser -d postgres -c "CREATE DATABASE ecommerce;"` then re-run init.sql |
| DAG not appearing in Airflow UI | pipeline_dag.py volume not mounted correctly | Verify the volume mount path in docker-compose.yml and confirm the file exists at the mounted path |
| `No module named 'psycopg2'` | pip packages not installed | Confirm `_PIP_ADDITIONAL_REQUIREMENTS` env var is set in docker-compose.yml; restart Airflow containers |
