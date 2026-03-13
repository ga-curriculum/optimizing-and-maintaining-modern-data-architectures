"""
Module 15 — Unified Pipeline DAG
Database Management with AI Integration | General Assembly

Orchestrates: PostgreSQL → transform → MongoDB → Redis cache → summary log

This is a reference implementation — it is complete and runnable.
Students use this to understand the full pipeline before optimizing it.

Schedule: @hourly (auto-trigger every hour)
Manual trigger: available via Airflow UI → unified_pipeline → Play button

Dependencies (installed via _PIP_ADDITIONAL_REQUIREMENTS in docker-compose.yml):
  psycopg2-binary, pymongo, redis
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

# ---------------------------------------------------------------------------
# Default arguments applied to all tasks
# ---------------------------------------------------------------------------
default_args = {
    'retries': 2,
    'retry_delay': timedelta(minutes=3),
    'email_on_failure': False,
}


# ---------------------------------------------------------------------------
# Task 1: Extract recent orders from PostgreSQL
# ---------------------------------------------------------------------------
def extract_from_postgres(**context):
    """
    Read orders from the last 7 days from PostgreSQL unified schema.
    Pushes results as a list of tuples via XCom.
    Returns: int — number of rows extracted.
    """
    import psycopg2

    # Connection uses the Docker service name 'postgres_db' as hostname.
    # Docker's internal DNS resolves 'postgres_db' → container IP on pipeline_net.
    conn = psycopg2.connect(
        host='postgres_db',
        port=5432,
        dbname='ecommerce',
        user='dbuser',
        password='labpassword123',
    )
    cursor = conn.cursor()
    cursor.execute("""
        SELECT o.id            AS order_id,
               o.customer_id,
               o.status,
               o.total_amount,
               o.order_date
        FROM unified.orders o
        WHERE o.order_date >= NOW() - INTERVAL '7 days'
        ORDER BY o.order_date DESC
    """)
    rows = cursor.fetchall()
    # Convert tuples to serializable lists for XCom storage
    serializable_rows = [list(r) for r in rows]
    conn.close()

    # Push to XCom so downstream tasks can retrieve the data
    context['ti'].xcom_push(key='orders', value=serializable_rows)
    print(f"Extracted {len(serializable_rows)} orders from PostgreSQL.")
    return len(serializable_rows)


# ---------------------------------------------------------------------------
# Task 2: Transform and load into MongoDB
# ---------------------------------------------------------------------------
def transform_and_load_mongo(**context):
    """
    Pull orders from XCom, enrich each document with a processed_at timestamp,
    and insert the batch into MongoDB analytics.recent_orders collection.
    Returns: int — number of documents inserted.
    """
    from pymongo import MongoClient

    rows = context['ti'].xcom_pull(key='orders', task_ids='extract_from_postgres')
    if not rows:
        print("No rows to load. Skipping MongoDB insert.")
        return 0

    # Connection uses service name 'mongo_db' via pipeline_net
    client = MongoClient(
        'mongodb://mongouser:mongopassword@mongo_db:27017/',
        serverSelectionTimeoutMS=10000,
    )
    db = client['analytics']

    docs = []
    for r in rows:
        docs.append({
            'order_id':    r[0],
            'customer_id': r[1],
            'status':      r[2],
            'total_amount': float(r[3]) if r[3] is not None else None,
            'order_date':  str(r[4]),
            'processed_at': str(datetime.now()),
            'pipeline':    'unified_pipeline_v1',
        })

    if docs:
        result = db.recent_orders.insert_many(docs)
        print(f"Inserted {len(result.inserted_ids)} documents into MongoDB analytics.recent_orders.")

    client.close()
    return len(docs)


# ---------------------------------------------------------------------------
# Task 3: Cache pipeline summary in Redis
# ---------------------------------------------------------------------------
def cache_summary_in_redis(**context):
    """
    Compute a simple summary (order count, run timestamp) and store it in
    Redis with a 1-hour TTL. Key: pipeline:summary
    """
    import redis
    import json

    rows = context['ti'].xcom_pull(key='orders', task_ids='extract_from_postgres')
    order_count = len(rows) if rows else 0

    # Connection uses service name 'redis' via pipeline_net
    r = redis.Redis(host='redis', port=6379, decode_responses=True)

    summary = {
        'total_orders':  order_count,
        'pipeline':      'unified_pipeline_v1',
        'updated_at':    str(datetime.now()),
        'dag_run_id':    context['run_id'],
    }

    # TTL of 3600 seconds (1 hour) — matches the @hourly schedule
    r.setex('pipeline:summary', 3600, json.dumps(summary))
    print(f"Cached summary in Redis (TTL 3600s): {summary}")


# ---------------------------------------------------------------------------
# Task 4: Log pipeline completion
# ---------------------------------------------------------------------------
def send_completion_log(**context):
    """
    Log the completion of the pipeline run with key metrics.
    In a production system this task would send a Slack notification,
    write to a monitoring table, or call an alerting API.
    """
    extract_count = context['ti'].xcom_pull(task_ids='extract_from_postgres')
    mongo_count   = context['ti'].xcom_pull(task_ids='transform_and_load_mongo')

    print("=" * 60)
    print("Pipeline: unified_pipeline — RUN COMPLETE")
    print(f"  DAG Run ID    : {context['run_id']}")
    print(f"  Rows extracted: {extract_count}")
    print(f"  Docs to Mongo : {mongo_count}")
    print(f"  Completed at  : {datetime.now().isoformat()}")
    print("=" * 60)


# ---------------------------------------------------------------------------
# DAG definition
# ---------------------------------------------------------------------------
with DAG(
    dag_id='unified_pipeline',
    description='Module 15 — Extract from PostgreSQL, load to MongoDB and Redis',
    schedule_interval='@hourly',
    start_date=datetime(2025, 1, 1),
    default_args=default_args,
    catchup=False,
    tags=['module15', 'unified', 'etl'],
) as dag:

    extract = PythonOperator(
        task_id='extract_from_postgres',
        python_callable=extract_from_postgres,
    )

    load_mongo = PythonOperator(
        task_id='transform_and_load_mongo',
        python_callable=transform_and_load_mongo,
    )

    cache_redis = PythonOperator(
        task_id='cache_summary_in_redis',
        python_callable=cache_summary_in_redis,
    )

    log_done = PythonOperator(
        task_id='send_completion_log',
        python_callable=send_completion_log,
    )

    # Dependency graph:
    # extract → load_mongo  ─┐
    #         → cache_redis ─┘→ log_done
    extract >> [load_mongo, cache_redis] >> log_done
