#!/bin/bash

# ============================================================================
# Deploy BigQuery Scheduled Queries
# ============================================================================
# Usage: ./deploy_scheduled_queries.sh
# Prerequisites: gcloud CLI installed and authenticated
# ============================================================================

set -e  # Exit on error

PROJECT_ID="home-assistant-e8d2b"
DATASET="ha_data"
LOCATION="US"

echo "🚀 Deploying BigQuery Scheduled Queries..."
echo "Project: $PROJECT_ID"
echo "Dataset: $DATASET"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI not found. Please install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if bq is installed
if ! command -v bq &> /dev/null; then
    echo "❌ Error: bq CLI not found. It should be included with gcloud."
    exit 1
fi

# Set project
echo "📋 Setting active project..."
gcloud config set project $PROJECT_ID

# Test weekly query first
echo ""
echo "🧪 Testing weekly summary query..."
if bq query --use_legacy_sql=false --dry_run < weekly_summary_refresh.sql; then
    echo "✅ Weekly query syntax is valid"
else
    echo "❌ Weekly query has syntax errors. Please fix and try again."
    exit 1
fi

# Test monthly query
echo ""
echo "🧪 Testing monthly summary query..."
if bq query --use_legacy_sql=false --dry_run < monthly_summary_refresh.sql; then
    echo "✅ Monthly query syntax is valid"
else
    echo "❌ Monthly query has syntax errors. Please fix and try again."
    exit 1
fi

# Create weekly scheduled query
echo ""
echo "📅 Creating weekly scheduled query..."
WEEKLY_SQL=$(cat weekly_summary_refresh.sql | jq -Rs .)
bq mk --transfer_config \
  --project_id=$PROJECT_ID \
  --data_source=scheduled_query \
  --display_name="Weekly Home Summary Refresh" \
  --target_dataset=$DATASET \
  --schedule="every monday 06:00" \
  --location=$LOCATION \
  --params="{\"query\":$WEEKLY_SQL,\"write_disposition\":\"WRITE_APPEND\"}" \
  || echo "⚠️  Weekly query may already exist"

# Create monthly scheduled query
echo ""
echo "📅 Creating monthly scheduled query..."
MONTHLY_SQL=$(cat monthly_summary_refresh.sql | jq -Rs .)
bq mk --transfer_config \
  --project_id=$PROJECT_ID \
  --data_source=scheduled_query \
  --display_name="Monthly Home Summary Refresh" \
  --target_dataset=$DATASET \
  --schedule="1 of month 06:00" \
  --location=$LOCATION \
  --params="{\"query\":$MONTHLY_SQL,\"write_disposition\":\"WRITE_APPEND\"}" \
  || echo "⚠️  Monthly query may already exist"

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📊 View scheduled queries:"
echo "   https://console.cloud.google.com/bigquery/scheduled-queries?project=$PROJECT_ID"
echo ""
echo "🔍 List scheduled queries:"
echo "   bq ls --transfer_config --project_id=$PROJECT_ID --location=$LOCATION"
echo ""
echo "⚡ Manual trigger (for testing):"
echo "   1. Go to scheduled queries in BigQuery Console"
echo "   2. Click on query name"
echo "   3. Click 'Run now' button"
echo ""
