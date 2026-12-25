"""The statistics table is created on first use, so a new install needs no setup script."""
from types import SimpleNamespace

from google.api_core import exceptions as gcp_exceptions

from custom_components.bigquery_export.bigquery_ops import (
    STATISTICS_COLUMNS,
    statistics_table_definition,
)
from custom_components.bigquery_export.const import STATISTICS_TABLE_ID
from custom_components.bigquery_export.services import BigQueryExportService

CONFIG = {"project_id": "my-project", "dataset_id": "ha_data", "service_account_key": "{}"}


class FakeClient:
    def __init__(self, exists):
        self.exists = exists
        self.created = []
        self.get_calls = 0

    def get_table(self, ref):
        self.get_calls += 1
        if not self.exists:
            raise gcp_exceptions.NotFound("missing")
        return SimpleNamespace(project="my-project", dataset_id="ha_data", table_id=STATISTICS_TABLE_ID)

    def create_table(self, table):
        self.created.append(table)
        self.exists = True
        return table


def _service(client):
    service = BigQueryExportService(None, CONFIG)
    service._client = client
    return service


def test_definition_matches_the_merge_columns_and_layout():
    table = statistics_table_definition("my-project", "ha_data")

    assert table.table_id == "statistics_data"
    assert [f.name for f in table.schema] == STATISTICS_COLUMNS
    assert table.time_partitioning.field == "start_ts"
    assert table.require_partition_filter is True
    assert table.clustering_fields == ["statistic_id", "domain", "entity_id"]
    required = {f.name for f in table.schema if f.mode == "REQUIRED"}
    assert required == {"record_id", "statistic_id", "start_ts"}


def test_missing_table_is_created_once():
    client = FakeClient(exists=False)
    service = _service(client)

    service._ensure_statistics_table()
    service._ensure_statistics_table()

    assert len(client.created) == 1
    assert client.created[0].table_id == "statistics_data"
    assert client.get_calls == 1


def test_existing_table_is_left_alone():
    client = FakeClient(exists=True)
    service = _service(client)

    table = service._ensure_statistics_table()

    assert client.created == []
    assert table.table_id == "statistics_data"
