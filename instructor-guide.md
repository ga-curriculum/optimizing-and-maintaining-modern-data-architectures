# Instructor Guide — Module 15: Optimizing and Maintaining Modern Data Architectures

---

## Session Overview

| Item | Detail |
|------|--------|
| Duration | 120 minutes |
| Format | Instruction (60 min) + Lab (60 min) |
| Tools | PostgreSQL, MongoDB, Airflow, Redis, Docker, Apache Spark, BigQuery |
| Difficulty | Advanced |
| Week | 8, Class 15 |

---

## Timing Breakdown

| Time | Activity |
|------|----------|
| 0:00 – 0:05 | Welcome, module framing — "the maintenance crew" analogy |
| 0:05 – 0:20 | Section 1: Optimization across the stack (demo: EXPLAIN ANALYZE live) |
| 0:20 – 0:35 | Section 2: Backup, recovery, RPO/RPO — "the backup no one has tested" |
| 0:35 – 0:48 | Section 3: Cost-performance trade-offs (BigQuery cost estimation activity) |
| 0:48 – 1:00 | Section 4: AI-assisted optimization (live demo: paste EXPLAIN into AI) |
| 1:00 – 1:05 | Lab introduction — walk through docker-compose.yml, confirm prereqs |
| 1:05 – 2:00 | Lab: Integrating Tools for a Unified Data System |
| 2:00 – 2:10 | Debrief, Capstone preview, module wrap-up |

---

## Key Concepts to Emphasize

1. **Measure before optimizing.** The most common mistake is changing configuration or adding indexes without a before measurement. Stress that `EXPLAIN ANALYZE`, Airflow task duration history, and the Spark UI are the starting point — not optional.

2. **An untested backup is not a backup.** Students often conflate "having a backup script" with "having a working recovery process." The monthly recovery drill example in Section 2 should be treated as a production requirement, not a nice-to-have.

3. **Cost visibility is a team responsibility.** Individual engineers often assume someone else is watching cloud spend. Introduce the concept of FinOps: engineers who understand what their code costs are more valuable than those who do not. The BigQuery `INFORMATION_SCHEMA.JOBS` query in Section 3 is a tool every data engineer should run weekly.

4. **AI-assisted optimization requires human validation.** The before/after EXPLAIN ANALYZE example in Section 4 is designed to show AI at its most useful. Use it to demonstrate the correct workflow: measure → ask AI → evaluate → implement one change → re-measure. Emphasize that AI cannot know write frequency, team expertise, or business constraints.

5. **Architecture is operational, not just structural.** By Module 15, students have built individual components. This module reframes the work: the diagram on the whiteboard is the easy part; operating the system in production is the hard part.

---

## Common Misconceptions

1. **"I set up VACUUM on autovacuum, so I never need to think about it."**
   Autovacuum works well for moderate workloads, but it has thresholds that may not trigger quickly enough for high-write tables. Show `pg_stat_user_tables.n_dead_tup` to illustrate tables where autovacuum is not keeping up. Teach students to monitor this and set `autovacuum_vacuum_scale_factor` per table if needed.

2. **"Adding more indexes always makes the database faster."**
   Each index adds write overhead on INSERT, UPDATE, and DELETE. A heavily indexed table on a write-intensive workload can be slower overall than a less-indexed one. Stress the importance of checking `pg_stat_user_indexes.idx_scan = 0` for unused indexes before adding more.

3. **"Spark performance is mainly about adding more memory."**
   Students default to increasing executor memory when Spark jobs are slow. The more common root cause is partition imbalance (data skew), insufficient shuffle partitions, or a missing broadcast join hint. Teach the diagnosis-first workflow: look at the Spark UI stage timeline before touching configuration.

---

## Discussion Prompts

**Prompt 1:** "You are joining a company as a data engineer. On your first day, you discover there are no backup verification tests and no documented RPO or RTO. The CEO asks you to 'make the data systems more reliable.' What are the first three things you do, and in what order?"

**Prompt 2:** "Your team has built a beautiful unified data pipeline. It works perfectly. Three months later, the monthly cloud bill has tripled. No one made any changes — the data volume just grew. Walk through how you would diagnose and address this. What monitoring would you have set up at launch to catch this earlier?"

---

## Notes

### Docker Resource Requirements

The full docker-compose stack for this lab requires:
- **4 GB RAM minimum** allocated to Docker Desktop. Check: Docker Desktop → Settings → Resources → Memory.
- 2+ CPU cores.
- If students have 8 GB machines, they may need to close other applications before starting.

### Service Startup Order

Services take time to initialize. Remind students:
- PostgreSQL takes 10–15 seconds to accept connections after startup.
- Airflow requires database initialization (`airflow db init`) before the first run.
- MongoDB takes 5–10 seconds for the replica set to elect a primary.
- Healthchecks in docker-compose.yml handle `depends_on` ordering, but students should wait for all services to show "healthy" before running the DAG.

### Airflow Initialization Step

Before students can use the Airflow webserver, they need to initialize the metadata database:

```bash
docker compose exec airflow_scheduler airflow db init
docker compose exec airflow_scheduler airflow users create \
    --username admin --password admin \
    --firstname Admin --lastname User \
    --role Admin --email admin@example.com
```

Document this step on the board or in a shared reference — it is a common point of confusion.

### Airflow pip Packages

The `apache/airflow:2.8.0` image does not include `psycopg2` or `pymongo` by default. Students need to either:
- Use a custom Dockerfile that extends the base image and adds packages, OR
- Use `_PIP_ADDITIONAL_REQUIREMENTS` in the docker-compose environment:
  ```yaml
  environment:
    _PIP_ADDITIONAL_REQUIREMENTS: "psycopg2-binary pymongo redis"
  ```
  This is already included in the lab's docker-compose.yml.

### BigQuery Cost Exercise

If students do not have a BigQuery project, the cost calculation in Section 3 can be done as a whiteboard exercise using the pricing table provided. The `INFORMATION_SCHEMA.JOBS` query requires a real BigQuery project — if that is not available, show the output as a screenshot or substitute a PostgreSQL log analysis exercise using pgBadger.

### Timing Note

Section 1 (Stack Optimization) is the most content-dense. If running behind, compress the MongoDB and Docker subsections to brief overviews and spend more time on the PostgreSQL `EXPLAIN ANALYZE` live demo — it is the most immediately applicable skill.
