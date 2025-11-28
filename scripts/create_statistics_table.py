#!/usr/bin/env python3
"""
Create BigQuery statistics_data table.

This script reads your BigQuery configuration and creates the statistics_data
table with proper partitioning and clustering.

Usage:
    python3 scripts/create_statistics_table.py [--dry-run]
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from google.cloud import bigquery
    from google.oauth2 import service_account
except ImportError:
    print("Error: google-cloud-bigquery not installed")
    print("Install with: pip install google-cloud-bigquery")
    sys.exit(1)


def load_config():
    """Load BigQuery config from various sources."""
    # Try to read from Home Assistant config first
    config_paths = [
        Path.home() / ".homeassistant" / "custom_components" / "bigquery_export" / ".bigquery_config.json",
        Path("/config/custom_components/bigquery_export/.bigquery_config.json"),
    ]

    for config_path in config_paths:
        if config_path.exists():
            with open(config_path) as f:
                return json.load(f)

    # Fallback: prompt user
    print("BigQuery configuration not found. Please provide:")
    project_id = input("Project ID: ").strip()
    dataset_id = input("Dataset ID: ").strip()
    key_path = input("Service account key path: ").strip()

    return {
        "project_id": project_id,
        "dataset_id": dataset_id,
        "service_account_key_path": key_path
    }


def get_bigquery_client(config):
    """Create authenticated BigQuery client."""
    if "service_account_key_path" in config:
        key_path = Path(config["service_account_key_path"])
        if key_path.exists():
            credentials = service_account.Credentials.from_service_account_file(str(key_path))
            return bigquery.Client(credentials=credentials, project=config["project_id"])

    # Try default credentials
    return bigquery.Client(project=config["project_id"])


def create_table(dry_run=False):
    """Create the statistics_data table."""
    print("=" * 60)
    print("BigQuery Statistics Table Creation")
    print("=" * 60)

    # Load config
    print("\n1. Loading configuration...")
    config = load_config()
    project_id = config["project_id"]
    dataset_id = config["dataset_id"]

    print(f"   Project: {project_id}")
    print(f"   Dataset: {dataset_id}")
    print(f"   Table: statistics_data")

    # Load SQL
    print("\n2. Loading DDL...")
    sql_path = Path(__file__).parent.parent / "sql" / "create_statistics_table.sql"
    with open(sql_path) as f:
        ddl = f.read()

    # Replace placeholders
    ddl = ddl.replace("{project_id}", project_id)
    ddl = ddl.replace("{dataset_id}", dataset_id)

    if dry_run:
        print("\n" + "=" * 60)
        print("DRY RUN - SQL to be executed:")
        print("=" * 60)
        print(ddl)
        print("=" * 60)
        print("\nNo changes made. Run without --dry-run to create table.")
        return

    # Create client
    print("\n3. Connecting to BigQuery...")
    try:
        client = get_bigquery_client(config)
        print("   ✅ Connected successfully")
    except Exception as e:
        print(f"   ❌ Connection failed: {e}")
        sys.exit(1)

    # Execute DDL
    print("\n4. Creating table...")
    try:
        # Split by semicolon to handle multiple statements
        statements = [s.strip() for s in ddl.split(';') if s.strip() and not s.strip().startswith('--')]

        for i, statement in enumerate(statements, 1):
            if not statement:
                continue

            print(f"   Executing statement {i}/{len(statements)}...")
            query_job = client.query(statement)
            query_job.result()  # Wait for completion

            if "CREATE TABLE" in statement:
                print("   ✅ Table created successfully")
            elif "CREATE VIEW" in statement:
                print("   ✅ View created successfully")
            elif "SELECT" in statement:
                # Print verification results
                results = list(query_job.result())
                if results:
                    row = results[0]
                    print(f"   ✅ Verification: {row.table_name} ({row.table_type})")
                    print(f"      Size: {row.size_mb} MB")
                    print(f"      Rows: {row.row_count}")

    except Exception as e:
        print(f"   ❌ Table creation failed: {e}")
        sys.exit(1)

    # Verify
    print("\n5. Verifying table structure...")
    try:
        table_ref = f"{project_id}.{dataset_id}.statistics_data"
        table = client.get_table(table_ref)

        print(f"   ✅ Table exists: {table.table_id}")
        print(f"   ✅ Partitioning: {table.time_partitioning.field if table.time_partitioning else 'None'}")
        print(f"   ✅ Clustering: {', '.join(table.clustering_fields) if table.clustering_fields else 'None'}")
        print(f"   ✅ Schema fields: {len(table.schema)}")

    except Exception as e:
        print(f"   ❌ Verification failed: {e}")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("✅ Table creation complete!")
    print("=" * 60)
    print(f"\nTable: {project_id}.{dataset_id}.statistics_data")
    print(f"View:  {project_id}.{dataset_id}.statistics_data_view")
    print("\nNext steps:")
    print("1. Verify in BigQuery console")
    print("2. Run validation query")
    print("3. Proceed to Task 1.2")


def main():
    parser = argparse.ArgumentParser(description="Create BigQuery statistics_data table")
    parser.add_argument("--dry-run", action="store_true", help="Show SQL without executing")
    args = parser.parse_args()

    create_table(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
