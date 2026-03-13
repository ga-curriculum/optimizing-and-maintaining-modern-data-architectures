# Lab Answers: Integrating Tools for a Unified Data System

**Name:**
**Date:**
**Module:** 15 — Optimizing and Maintaining Modern Data Architectures

---

## Task 1 — Docker Compose Service Status

**Command run:**

```bash
docker compose ps
```

**Output:**

```
-- paste your docker compose ps output here
```

**All six services listed and healthy? (yes / no):**

>

---

## Task 2 — PostgreSQL Schema Verification

**Query:**

```sql
-- paste your row count query here
```

**Output:**

```
-- paste your results here
-- Expected: customers=10, products=15, orders=25, order_items=50
```

---

## Task 3 — Airflow DAG Run Durations

**DAG triggered successfully? (yes / no):**

>

**Task durations (from Airflow UI — Run Details):**

| Task | Duration |
|------|---------|
| extract_from_postgres | |
| transform_and_load_mongo | |
| cache_summary_in_redis | |
| send_completion_log | |

**Which task was slowest? Why do you think that is?**

>

---

## Task 4 — MongoDB Verification

**Command run:**

```bash
-- paste your mongosh commands here
```

**Output:**

```
-- paste the result of db.recent_orders.find().limit(5).pretty()
```

**How many documents were inserted?**

>

**What fields does each document contain?**

>

---

## Task 5 — Redis Verification

**Commands run:**

```bash
GET pipeline:summary
TTL pipeline:summary
```

**Output:**

```
-- paste the GET result (JSON string) here
```

**TTL remaining (seconds):**

>

**What does the summary JSON contain?**

>

---

## Task 6 — EXPLAIN ANALYZE (Before Optimization)

**Query:**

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

**Full EXPLAIN ANALYZE output:**

```
-- paste the full output here
```

**Analysis:**

Does the plan show sequential scans (Seq Scan) or index scans (Index Scan)?

>

What is the execution time (ms)?

>

Which table appears to be the largest contributor to the scan cost?

>

---

## Task 7 — After Optimization

**Indexes created:**

```sql
CREATE INDEX CONCURRENTLY idx_unified_orders_customer_id
  ON unified.orders(customer_id);

CREATE INDEX CONCURRENTLY idx_unified_order_items_order_id
  ON unified.order_items(order_id);
```

**EXPLAIN ANALYZE output (after):**

```
-- paste the new output here
```

**Execution time before (ms):**

>

**Execution time after (ms):**

>

**Percentage improvement:**

>

**Did the plan change from Seq Scan to Index Scan? (yes / no):**

>

---

## Task 8 — AI-Assisted Query Analysis

**AI assistant used:**

>

**Prompt submitted:**

> "Explain this PostgreSQL execution plan in plain English and suggest specific optimizations. Include index recommendations and any anti-patterns you see."

**3 specific recommendations from the AI:**

1.
2.
3.

**Did the AI's index suggestions match what you implemented in Task 7?**

>

**Did the AI suggest anything you would NOT implement in a production system? If so, what and why?**

>

---

## Task 9 — Architecture Summary

**Role of each service:**

| Service | Role in this pipeline |
|---------|----------------------|
| PostgreSQL | |
| MongoDB | |
| Redis | |
| Airflow | |

**One optimization lever per service (your own words):**

| Service | Optimization lever |
|---------|-------------------|
| PostgreSQL | |
| MongoDB | |
| Redis | |
| Airflow | |

**Backup strategy for this system:**

Target RPO:

>

Target RTO:

>

Backup method for PostgreSQL (and why):

>

Backup method for MongoDB (and why):

>

---

## Task 10 — Monthly Cost Estimate

**Cloud provider chosen:**

>

| Component | Cloud Equivalent | Spec | Estimated Monthly Cost |
|-----------|-----------------|------|----------------------|
| PostgreSQL | | | $ |
| MongoDB | | | $ |
| Redis | | | $ |
| Airflow | | | $ |
| Storage (backups) | | | $ |
| **Total** | | | **$** |

**Largest cost driver:**

>

**One change to reduce monthly cost by 20%+ without changing pipeline functionality:**

>

---

## AI Reflection

Take the slow query from Task 6 (before adding indexes) and run `EXPLAIN ANALYZE` on it. Then paste the output into an AI assistant and ask:

> *"Explain this PostgreSQL execution plan in plain English and suggest specific optimizations. Include index recommendations and any anti-patterns you see."*

**What did the AI suggest? (List 3 specific recommendations)**

>

**Did you implement any of the suggestions? What changed in the execution plan?**

>

**What is one architectural recommendation the AI made that you would NOT follow, and why?**

>

---

## Final Reflection

**One thing that clicked for you in this lab:**

>

**One thing you are still unsure about:**

>

**One question you want to bring to the next class (Module 16 — Capstone):**

>
