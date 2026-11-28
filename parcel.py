import json

def load_parcels(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    parcels = data["parcels"]
    capacity = data["capacity"]

    if not isinstance(parcels, list):
        raise ValueError("Parcels must be provided as a list.")

    if not isinstance(capacity, int) or capacity < 0:
        raise ValueError("Courier capacity must be a non-negative integer.")

    required_fields = {"id", "priority", "value", "weight", "destination"}
    seen_ids = set()

    for parcel in parcels:
        if not required_fields.issubset(parcel):
            raise ValueError("A parcel is missing required fields.")

        if parcel["id"] in seen_ids:
            raise ValueError(f"Duplicate parcel ID: {parcel['id']}")

        seen_ids.add(parcel["id"])

        if not isinstance(parcel["priority"], int):
            raise ValueError("Parcel priority must be an integer.")

        if not isinstance(parcel["value"], (int, float)):
            raise ValueError("Parcel value must be numeric.")

        if parcel["value"] < 0:
            raise ValueError("Parcel value cannot be negative.")

        if not isinstance(parcel["weight"], int) or parcel["weight"] < 0:
            raise ValueError("Parcel weight must be a non-negative integer.")

        if not isinstance(parcel["destination"], str):
            raise ValueError("Parcel destination must be a string.")

    return parcels, capacity


def load_locations(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    hub = data["hub"]
    locations = data["locations"]
    roads = data["roads"]

    if hub not in locations:
        raise ValueError("The delivery hub must be in the locations list.")

    if len(locations) != len(set(locations)):
        raise ValueError("Duplicate location IDs found.")

    if not roads and len(locations) > 1:
        raise ValueError("Road data is missing.")

    return hub, locations, roads
