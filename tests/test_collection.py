"""Test WFS identities, original claims and fail-closed totals."""

import json
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest

from dusseldorf import DisabledParking, ODPDusseldorf, ODPDusseldorfError

from . import load_fixtures


def publication() -> dict[str, Any]:
    """Add the current UUID property to the older response fixture."""
    data = json.loads(load_fixtures("disabled_parkings.json"))
    for feature in data["features"]:
        feature["properties"]["_uuid"] = feature["id"].split(".")[1]
    return data


async def test_collection() -> None:
    """Retain nullable counts, full identifiers and original strings."""
    data = publication()
    for feature, count in zip(
        data["features"][:3], [None, "0 Stellplätze", "125 Stellplätze"], strict=True
    ):
        feature["properties"]["anzahl"] = count
    with patch.object(ODPDusseldorf, "_request", AsyncMock(return_value=data)):
        result = await ODPDusseldorf().parking_collection()
    assert result.total_count == len(result.records) == 10
    assert result.complete
    assert result.pages_fetched == 1
    assert [r.parking.number for r in result.records[:3]] == [None, 0, 125]
    assert result.records[0].id == data["features"][0]["id"]
    assert result.records[0].source_attributes == data["features"][0]["properties"]
    assert DisabledParking.from_dict(data["features"][0]).number is None


@pytest.mark.parametrize(
    "problem",
    ["empty", "partial", "bool", "crs", "duplicate", "id", "point", "count", "next"],
)
async def test_reject_collection(problem: str) -> None:
    """Never expose a partial or malformed selection."""
    data = publication()
    first = data["features"][0]
    match problem:
        case "empty":
            data["features"] = []
        case "partial":
            data["features"].pop()
        case "bool":
            data["numberReturned"] = True
        case "crs":
            data["crs"]["properties"]["name"] = "EPSG:25832"
        case "duplicate":
            data["features"][1] = first
        case "id":
            first["id"] = "other"
        case "point":
            first["geometry"]["coordinates"][0] = False
        case "count":
            first["properties"]["anzahl"] = "12-20 Stellplätze"
        case "next":
            data["links"] = [{"rel": "next"}]
    with (
        patch.object(ODPDusseldorf, "_request", AsyncMock(return_value=data)),
        pytest.raises(ODPDusseldorfError),
    ):
        await ODPDusseldorf().parking_collection()
