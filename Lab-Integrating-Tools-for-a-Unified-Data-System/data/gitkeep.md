# data/

This directory contains all data files for the lab:

- `docker-compose.yml` — full multi-service stack (PostgreSQL, MongoDB, Redis, Airflow)
- `pipeline_dag.py` — Airflow DAG for the unified pipeline (reference implementation)
- `init.sql` — PostgreSQL schema and seed data for the `unified` schema
- `architecture_reference.json` — tool responsibilities, backup strategies, cost optimization reference
