from unittest.mock import (
    MagicMock,
    patch,
)

import pytest

from galaxy import exceptions
from galaxy.model import (
    DatasetCollection,
    HistoryDatasetCollectionAssociation,
)
from galaxy.tools import MergeCollectionTool


def _make_hdca(collection_type: str) -> HistoryDatasetCollectionAssociation:
    dc = DatasetCollection(collection_type=collection_type)
    return HistoryDatasetCollectionAssociation(collection=dc)


def test_merge_collection_rejects_mismatched_collection_types():
    tool = MergeCollectionTool.__new__(MergeCollectionTool)
    tool.outputs = {"output": MagicMock()}
    output_collections = MagicMock()
    incoming = {
        "inputs": [
            {"input": _make_hdca("list:paired")},
            {"input": _make_hdca("list")},
        ]
    }
    with (
        patch.object(tool, "_add_datasets_to_history"),
        pytest.raises(exceptions.MessageException, match=r"list.*list:paired"),
    ):
        tool.produce_outputs(
            trans=MagicMock(),
            out_data={},
            output_collections=output_collections,
            incoming=incoming,
            history=MagicMock(),
        )
    output_collections.create_collection.assert_not_called()


def test_merge_collection_allows_matching_collection_types():
    tool = MergeCollectionTool.__new__(MergeCollectionTool)
    tool.outputs = {"output": MagicMock()}
    output_collections = MagicMock()
    incoming = {
        "inputs": [
            {"input": _make_hdca("list:paired")},
            {"input": _make_hdca("list:paired")},
        ]
    }
    with patch.object(tool, "_add_datasets_to_history"):
        tool.produce_outputs(
            trans=MagicMock(),
            out_data={},
            output_collections=output_collections,
            incoming=incoming,
            history=MagicMock(),
        )
    output_collections.create_collection.assert_called_once()
