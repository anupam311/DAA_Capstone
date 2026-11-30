import json
from pathlib import Path

def load_parcels(file_path):
    """Load and validate parcels from the standard JSON format."""
    with Path(file_path).open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Parcel data must be a JSON object.")

    parcels = data.get("parcels")
    capacity = data.get("capacity")

    if not isinstance(parcels, list) or not parcels:
        raise ValueError("Parcel data must contain at least one parcel.")

    if (
        isinstance(capacity, bool)
        or not isinstance(capacity, int)
        or capacity < 0
    ):
        raise ValueError("Courier capacity must be a non-negative integer.")

    required_fields = {
        "id", "priority", "value", "weight", "destination"
    }

    seen_ids = set()
    validated_parcels = []

    for index, parcel in enumerate(parcels, start=1):
        if not isinstance(parcel, dict):
            raise ValueError(f"Parcel row {index} must be an object.")

        missing = required_fields - parcel.keys()

        if missing:
            raise ValueError(
                f"Parcel row {index} is missing fields: "
                f"{', '.join(sorted(missing))}"
            )

        parcel_id = str(parcel["id"]).strip()
        destination = str(parcel["destination"]).strip()

        if not parcel_id:
            raise ValueError(f"Parcel row {index} has an empty ID.")

        if not destination:
            raise ValueError(
                f"Parcel {parcel_id} has an empty destination."
            )

        if parcel_id in seen_ids:
            raise ValueError(f"Duplicate parcel ID: {parcel_id}")

        seen_ids.add(parcel_id)

        priority = parcel["priority"]
        value = parcel["value"]
        weight = parcel["weight"]

        if isinstance(priority, bool) or not isinstance(priority, int):
            raise ValueError(
                f"Priority of parcel {parcel_id} must be an integer."
            )

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or value < 0
        ):
            raise ValueError(
                f"Value of parcel {parcel_id} must be non-negative and numeric."
            )

        if (
            isinstance(weight, bool)
            or not isinstance(weight, int)
            or weight < 0
        ):
            raise ValueError(
                f"Weight of parcel {parcel_id} must be a non-negative integer."
            )

        validated_parcels.append({
            "id": parcel_id,
            "priority": priority,
            "value": value,
            "weight": weight,
            "destination": destination
        })

    return validated_parcels, capacity


def load_locations(file_path):
    """Load and validate the standard JSON road network."""
    with Path(file_path).open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Location data must be a JSON object.")

    hub = data.get("hub")
    locations = data.get("locations")
    roads = data.get("roads")

    if not isinstance(hub, str) or not hub.strip():
        raise ValueError("The delivery hub must be a non-empty string.")

    if not isinstance(locations, list) or not locations:
        raise ValueError("Locations must be provided as a non-empty list.")

    if not all(isinstance(location, str) and location.strip()
               for location in locations):
        raise ValueError("Every location must be a non-empty string.")

    if len(locations) != len(set(locations)):
        raise ValueError("Duplicate location IDs found.")

    if hub not in locations:
        raise ValueError("The delivery hub must be in the locations list.")

    if not isinstance(roads, list):
        raise ValueError("Roads must be provided as a list.")

    if not roads and len(locations) > 1:
        raise ValueError("Road data is missing.")

    validated_roads = []

    for index, road in enumerate(roads, start=1):
        if not isinstance(road, (list, tuple)) or len(road) != 3:
            raise ValueError(
                f"Road {index} must contain source, destination, and distance."
            )

        source, destination, distance = road

        if source not in locations or destination not in locations:
            raise ValueError(
                f"Road {index} references an unknown location."
            )

        if (
            isinstance(distance, bool)
            or not isinstance(distance, (int, float))
            or distance < 0
        ):
            raise ValueError(
                f"Road {index} must have a non-negative numeric distance."
            )

        validated_roads.append([source, destination, distance])

    return hub, locations, validated_roads
