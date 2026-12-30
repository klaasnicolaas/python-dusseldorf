"""Models for Open Data Platform of Dusseldorf."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID


@dataclass
class ParkAndRide:
    """Object representing a ParkAndRide."""

    entry_id: int
    name: str
    address: str
    district: int | None
    neighbourhood: str | None
    public_transport: str
    longitude: float
    latitude: float

    @classmethod
    def from_dict(cls: type[ParkAndRide], data: dict[str, Any]) -> ParkAndRide:
        """Return a ParkAndRide object from a dictionary.

        Args:
        ----
            data: The data from the API.

        Returns:
        -------
            A ParkAndRide object.

        """
        return cls(
            entry_id=int(data["entry_id"]),
            name=data["name"],
            address=set_address(
                data["strasse"],
                data["hausnummer"],
            ),
            district=data["stadtbezirk"] or None,
            neighbourhood=str(data["stadt"][11:]) or None,
            public_transport=data["nahverkehr"],
            longitude=float(data["longitude"]),
            latitude=float(data["latitude"]),
        )


@dataclass
class DisabledParking:
    """Object representing a DisabledParking."""

    entry_id: str
    number: int | None
    address: str
    district: str
    time_limit: str | None
    note: str | None

    longitude: float
    latitude: float
    last_update: datetime

    @classmethod
    def from_dict(cls: type[DisabledParking], data: dict[str, Any]) -> DisabledParking:
        """Return a DisabledParking object from a dictionary.

        Args:
        ----
            data: The data from the API.

        Returns:
        -------
            A DisabledParking object.

        """
        attr = data["properties"]
        coordinates = data["geometry"]["coordinates"]
        return cls(
            entry_id=data["id"].replace("behindertenparkplatz.", ""),
            number=_capacity(attr["anzahl"]),
            address=attr["adresse"].strip(),
            district=attr["stadtteil"],
            time_limit=attr.get("zeitbegrenzung") or None,
            note=attr.get("beschreibung") or None,
            longitude=float(coordinates[0]),
            latitude=float(coordinates[1]),
            last_update=datetime.strptime(
                attr["_last_update"],
                "%Y-%m-%d",
            ).replace(tzinfo=UTC),
        )


@dataclass
class Garage:
    """Object representing a Garage."""

    entry_id: int
    name: str
    address: str
    location: str
    longitude: float
    latitude: float

    @classmethod
    def from_dict(cls: type[Garage], data: dict[str, Any]) -> Garage:
        """Return a Garage object from a dictionary.

        Args:
        ----
            data: The data from the API.

        Returns:
        -------
            A Garage object.

        """
        return cls(
            entry_id=int(data["entry_id"]),
            name=data["name"],
            address=data["adresse_zufahrt"],
            location=data["ort"],
            longitude=float(data["longitude"]),
            latitude=float(data["latitude"]),
        )


def set_address(street: str, number: str) -> str:
    """Set the address.

    Args:
    ----
        street: The street name.
        number: The house number.

    Returns:
    -------
        The address.

    """
    return f"{street} {number}"


def _capacity(value: str | None) -> int | None:
    """Parse the whole count and distinguish missing capacity from zero."""
    if value is None:
        return None
    match = re.fullmatch(r"([0-9]+)\s+Stellpl(?:atz|ätze)", value.strip())
    if not match:
        msg = "Invalid parking capacity"
        raise ValueError(msg)
    return int(match[1])


@dataclass(frozen=True)
class ParkingRecord:
    """A WFS feature with its original identifier and unmodified properties."""

    id: str
    parking: DisabledParking
    source_attributes: dict[str, Any]

    @classmethod
    def from_feature(cls, feature: dict[str, Any]) -> ParkingRecord:
        """Check the point and both forms of the municipal identity."""
        attrs = feature["properties"]
        uid = attrs["_uuid"]
        if (
            feature["type"] != "Feature"
            or not isinstance(uid, str)
            or str(UUID(uid)) != uid
            or feature["id"] != f"behindertenparkplatz.{uid}"
        ):
            msg = "Invalid parking feature identity"
            raise ValueError(msg)
        geometry = feature["geometry"]
        coords = geometry["coordinates"]
        if (
            geometry["type"] != "Point"
            or not isinstance(coords, list)
            or len(coords) != 2
            or not all(
                isinstance(v, (float, int))
                and not isinstance(v, bool)
                and math.isfinite(v)
                for v in coords
            )
            or not -180 <= coords[0] <= 180
            or not -90 <= coords[1] <= 90
        ):
            msg = "Invalid parking point"
            raise ValueError(msg)
        return cls(feature["id"], DisabledParking.from_dict(feature), attrs.copy())


@dataclass(frozen=True)
class ParkingCollection:
    """All matched WFS records from a single complete response."""

    records: tuple[ParkingRecord, ...]
    total_count: int
    pages_fetched: int = 1
    complete: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ParkingCollection:
        """Reject truncated collections, unexpected CRS and ambiguous IDs."""
        features = data["features"]
        counts = (data["numberMatched"], data["numberReturned"], data["totalFeatures"])
        if (
            data["type"] != "FeatureCollection"
            or data["crs"]["properties"]["name"] != "urn:ogc:def:crs:EPSG::4326"
            or not isinstance(features, list)
            or not features
            or any(
                isinstance(n, bool) or not isinstance(n, int) or n != len(features)
                for n in counts
            )
            or any(link.get("rel") == "next" for link in data.get("links", []))
        ):
            msg = "Incomplete or invalid parking collection"
            raise ValueError(msg)
        records = tuple(ParkingRecord.from_feature(item) for item in features)
        if len({item.id for item in records}) != len(records):
            msg = "Duplicate parking feature"
            raise ValueError(msg)
        return cls(records, data["numberMatched"])
