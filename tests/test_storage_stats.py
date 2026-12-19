"""Storage statistics: history span, growth, attribute richness, free tier and cost."""
from datetime import date, datetime, timezone

import pytest

from custom_components.bigquery_export.storage_stats import (
    GIB,
    TIB,
    Pricing,
    build_stats,
    collect_storage_stats,
    monthly_storage_cost,
    partitions_query,
    query_usage_query,
    richness_query,
    summarize_partitions,
    summarize_queries,
    summarize_richness,
    summarize_storage,
)

TODAY = date(2026, 12, 19)


def _part(day: str, rows: int, size: int = 0) -> dict:
    return {"partition_id": day, "total_rows": rows, "total_logical_bytes": size}


# --- history and growth -----------------------------------------------------

def test_history_spans_oldest_to_newest_partition_in_weeks():
    stats = summarize_partitions(
        [_part("20261206", 10), _part("20261219", 10)], TODAY
    )
    assert stats["oldest_date"] == "2026-12-06"
    assert stats["newest_date"] == "2026-12-19"
    assert stats["weeks_of_data"] == 2.0
    assert stats["days_with_data"] == 2
    assert stats["missing_days"] == 12


def test_non_date_and_empty_partitions_are_ignored_for_history():
    stats = summarize_partitions(
        [
            _part("__NULL__", 5),
            _part("__UNPARTITIONED__", 5),
            _part("20261201", 0),
            _part("20261218", 7),
        ],
        TODAY,
    )
    assert stats["oldest_date"] == "2026-12-18"
    assert stats["days_with_data"] == 1
    assert stats["total_rows"] == 17


def test_growth_compares_last_seven_complete_days_with_the_seven_before():
    rows = [_part(f"202612{d:02d}", 100, 1000) for d in range(5, 12)]   # previous week
    rows += [_part(f"202612{d:02d}", 150, 2000) for d in range(12, 19)]  # last week
    rows.append(_part("20261219", 999, 9999))                            # today, partial
    stats = summarize_partitions(rows, TODAY)
    assert stats["rows_last_7_days"] == 1050
    assert stats["rows_previous_7_days"] == 700
    assert stats["rows_per_day"] == 150
    assert stats["row_growth_pct"] == 50.0
    assert stats["bytes_last_7_days"] == 14000
    assert stats["bytes_per_day"] == 2000
    assert stats["projected_bytes_30_days"] == 60000


def test_growth_is_unknown_without_a_previous_week():
    stats = summarize_partitions([_part("20261218", 10, 10)], TODAY)
    assert stats["row_growth_pct"] is None


def test_no_partitions_gives_empty_history():
    stats = summarize_partitions([], TODAY)
    assert stats["weeks_of_data"] is None
    assert stats["total_rows"] == 0
    assert stats["rows_last_7_days"] == 0


# --- storage, free tier, cost -----------------------------------------------

def _table(name, active_logical, long_logical=0, active_physical=0, long_physical=0, rows=1):
    return {
        "name": name,
        "rows": rows,
        "active_logical_bytes": active_logical,
        "long_term_logical_bytes": long_logical,
        "active_physical_bytes": active_physical,
        "long_term_physical_bytes": long_physical,
    }


def test_storage_cost_is_zero_inside_the_free_tier():
    assert monthly_storage_cost(4 * GIB, 5 * GIB, 0.02, 0.01, 10) == 0.0


def test_free_tier_is_taken_off_active_storage_first():
    # 60 GiB active + 8 GiB long term: 50 billable active, 8 billable long term.
    assert monthly_storage_cost(60 * GIB, 8 * GIB, 0.02, 0.01, 10) == pytest.approx(1.08)


def test_free_tier_left_over_from_active_reduces_long_term():
    # 4 GiB active uses 4 of the free 10; 6 more come off 20 GiB long term.
    assert monthly_storage_cost(4 * GIB, 20 * GIB, 0.02, 0.01, 10) == pytest.approx(0.14)


def test_storage_summary_totals_tables_and_prices_both_billing_models():
    stats = summarize_storage(
        [
            _table("sensor_data", 60 * GIB, 8 * GIB, 3 * GIB, 1 * GIB, rows=100),
            _table("statistics_data", 2 * GIB, 0, GIB // 2, 0, rows=50),
        ],
        billing_model=None,
        pricing=Pricing(),
    )
    assert stats["billing_model"] == "LOGICAL"
    assert stats["logical_bytes"] == 70 * GIB
    assert stats["physical_bytes"] == 4 * GIB + GIB // 2
    assert stats["storage_cost_logical"] == pytest.approx(52 * 0.02 + 8 * 0.01)
    assert stats["storage_cost_physical"] == 0.0
    assert stats["storage_cost"] == stats["storage_cost_logical"]
    assert stats["cheaper_billing_model"] == "PHYSICAL"
    assert stats["billing_model_saving"] == pytest.approx(1.12)
    assert stats["free_storage_used_pct"] == 700.0
    assert stats["compression_ratio"] == pytest.approx(15.6, abs=0.1)
    assert [t["name"] for t in stats["tables"]] == ["sensor_data", "statistics_data"]


def test_storage_summary_uses_the_dataset_billing_model():
    stats = summarize_storage(
        [_table("t", 60 * GIB, 0, 5 * GIB, 0)], billing_model="PHYSICAL", pricing=Pricing()
    )
    assert stats["billing_model"] == "PHYSICAL"
    assert stats["storage_cost"] == 0.0
    assert stats["free_storage_used_pct"] == 50.0
    assert stats["cheaper_billing_model"] == "PHYSICAL"
    assert stats["billing_model_saving"] == 0.0


def test_storage_summary_lists_largest_tables_first():
    stats = summarize_storage(
        [_table("small", GIB), _table("big", 5 * GIB)], None, Pricing()
    )
    assert [t["name"] for t in stats["tables"]] == ["big", "small"]


# --- attribute richness -----------------------------------------------------

def test_richness_reports_shares_of_rows():
    stats = summarize_richness(
        {
            "day": date(2026, 12, 18),
            "total_rows": 200,
            "with_attributes": 150,
            "attribute_only": 50,
            "entities": 12,
            "avg_attribute_bytes": 268.4,
            "avg_attribute_keys": 6.131,
        }
    )
    assert stats["attribute_rows_pct"] == 75.0
    assert stats["attribute_only_rows_pct"] == 25.0
    assert stats["richness_day"] == "2026-12-18"
    assert stats["richness_rows"] == 200
    assert stats["entities"] == 12
    assert stats["avg_attribute_bytes"] == 268
    assert stats["avg_attribute_keys"] == 6.1


def test_richness_is_unknown_when_the_day_has_no_rows():
    stats = summarize_richness({"day": date(2026, 12, 18), "total_rows": 0})
    assert stats["attribute_rows_pct"] is None
    assert stats["attribute_only_rows_pct"] is None


def test_richness_is_unknown_when_not_collected():
    assert summarize_richness(None)["attribute_rows_pct"] is None


# --- query usage ------------------------------------------------------------

def test_query_usage_against_the_free_tier_and_projected_to_month_end():
    # 19 days into a 31-day month, a quarter of the free tier used.
    stats = summarize_queries(
        {"jobs": 100, "bytes_billed": TIB // 4}, TODAY, Pricing()
    )
    assert stats["query_bytes_billed"] == TIB // 4
    assert stats["query_jobs"] == 100
    assert stats["free_query_used_pct"] == 25.0
    assert stats["free_query_projected_pct"] == pytest.approx(25 * 31 / 19, abs=0.1)
    assert stats["query_cost"] == 0.0
    assert stats["query_cost_projected"] == 0.0


def test_query_cost_applies_beyond_the_free_tier():
    stats = summarize_queries({"jobs": 1, "bytes_billed": 3 * TIB}, TODAY, Pricing())
    assert stats["query_cost"] == pytest.approx(12.5)
    assert stats["free_query_used_pct"] == 300.0


def test_query_usage_is_unknown_when_not_available():
    stats = summarize_queries(None, TODAY, Pricing())
    assert stats["free_query_used_pct"] is None
    assert stats["query_cost"] is None


# --- combined ---------------------------------------------------------------

def test_total_cost_adds_storage_and_projected_query_cost():
    stats = build_stats(
        tables=[_table("sensor_data", 60 * GIB, 8 * GIB)],
        billing_model=None,
        partitions=[_part("20261218", 10, 10)],
        richness=None,
        query_usage={"jobs": 1, "bytes_billed": 3 * TIB},
        today=TODAY,
        errors={},
    )
    projected = (3 * 31 / 19 - 1) * 6.25
    assert stats["query_cost_projected"] == pytest.approx(projected, abs=0.01)
    assert stats["monthly_cost"] == pytest.approx(1.08 + projected, abs=0.01)


def test_total_cost_is_storage_only_when_query_usage_is_unknown():
    stats = build_stats(
        tables=[_table("sensor_data", 60 * GIB, 8 * GIB)],
        billing_model=None,
        partitions=[],
        richness=None,
        query_usage=None,
        today=TODAY,
        errors={"query_usage": "Access Denied"},
    )
    assert stats["monthly_cost"] == pytest.approx(1.08)
    assert stats["errors"] == {"query_usage": "Access Denied"}


# --- SQL --------------------------------------------------------------------

def test_partitions_query_reads_table_metadata_only():
    sql = partitions_query("proj", "ds", "sensor_data")
    assert "`proj.ds.INFORMATION_SCHEMA.PARTITIONS`" in sql
    assert "table_name = 'sensor_data'" in sql


def test_richness_query_is_limited_to_one_day_partition():
    sql = richness_query("proj", "ds", "sensor_data", date(2026, 12, 18))
    assert "`proj.ds.sensor_data`" in sql
    assert "DATE(last_changed) = '2026-12-18'" in sql


def test_query_usage_query_uses_the_dataset_region():
    sql = query_usage_query("proj", "US")
    assert "`proj.region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT" in sql


# --- collection -------------------------------------------------------------

class _FakeTable:
    def __init__(self, table_id, props):
        self.table_id = table_id
        self._properties = props


class _FakeDataset:
    location = "US"
    _properties = {"storageBillingModel": "PHYSICAL"}


class _FakeClient:
    def __init__(self, fail=()):
        self.fail = fail
        self.queries = []

    def get_dataset(self, ref):
        return _FakeDataset()

    def list_tables(self, ref):
        return [_FakeTable("sensor_data", {}), _FakeTable("a_view", {})]

    def get_table(self, item):
        if item.table_id == "a_view":
            return _FakeTable("a_view", {"type": "VIEW"})
        return _FakeTable(
            "sensor_data",
            {
                "type": "TABLE",
                "numRows": "100",
                "numActiveLogicalBytes": str(60 * GIB),
                "numLongTermLogicalBytes": str(8 * GIB),
                "numActivePhysicalBytes": str(3 * GIB),
                "numLongTermPhysicalBytes": str(GIB),
            },
        )

    def query(self, sql):
        self.queries.append(sql)
        client = self

        class _Job:
            def result(self):
                if "INFORMATION_SCHEMA.PARTITIONS" in sql:
                    if "partitions" in client.fail:
                        raise RuntimeError("no partitions")
                    return [_part("20261218", 10, 10)]
                if "JOBS_BY_PROJECT" in sql:
                    if "query_usage" in client.fail:
                        raise RuntimeError("Access Denied: jobs.listAll")
                    return [{"jobs": 3, "bytes_billed": TIB // 2}]
                return [
                    {
                        "total_rows": 10,
                        "with_attributes": 5,
                        "attribute_only": 2,
                        "entities": 4,
                        "avg_attribute_bytes": 100.0,
                        "avg_attribute_keys": 3.0,
                    }
                ]

        return _Job()


NOW = datetime(2026, 12, 19, 15, 0, tzinfo=timezone.utc)


def test_collect_gathers_everything_into_one_stats_dict():
    client = _FakeClient()
    stats = collect_storage_stats(client, "proj", "ds", "sensor_data", NOW)
    assert stats["billing_model"] == "PHYSICAL"
    assert stats["logical_bytes"] == 68 * GIB
    assert [t["name"] for t in stats["tables"]] == ["sensor_data"]
    assert stats["newest_date"] == "2026-12-18"
    assert stats["attribute_rows_pct"] == 50.0
    assert stats["richness_day"] == "2026-12-18"
    assert stats["free_query_used_pct"] == 50.0
    assert stats["errors"] == {}
    assert stats["updated"] == NOW.isoformat()


def test_collect_keeps_going_when_one_source_is_denied():
    client = _FakeClient(fail=("query_usage",))
    stats = collect_storage_stats(client, "proj", "ds", "sensor_data", NOW)
    assert stats["free_query_used_pct"] is None
    assert "Access Denied" in stats["errors"]["query_usage"]
    assert stats["logical_bytes"] == 68 * GIB
    assert stats["attribute_rows_pct"] == 50.0
