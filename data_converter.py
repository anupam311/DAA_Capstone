import csv
import json
from pathlib import Path

from openpyxl import load_workbook

def normalize_header(header):
    """Normalize spreadsheet column names."""
    return (
        str(header).strip().lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("(km)", "")
        .strip("_")
    )


def normalize_record(record):
    """Convert common column-name variations to standard names."""
    aliases = {
        "parcel_id": "id",
        "destination_id": "destination",
        "from_location": "from",
        "to_location": "to",
        "source": "from",
        "target": "to",
        "distance_km": "distance",
        "max_capacity": "capacity",
        "starting_hub": "hub",
    }

    normalized = {}

    for key, value in record.items():
        if key is None:
            continue

        field = normalize_header(key)
        field = aliases.get(field, field)

        if isinstance(value, str):
            value = value.strip()

        normalized[field] = value

    return normalized

def to_integer(value, field_name):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be an integer.")

    if not number.is_integer():
        raise ValueError(f"{field_name} must be a whole number.")

    return int(number)


def to_number(value, field_name):
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be numeric.")

    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be numeric.")


def read_spreadsheet(file_path, preferred_sheet):
    """Read CSV or XLSX rows and return normalized dictionaries."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    extension = path.suffix.lower()

    if extension == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError(f"No column headers found in {path.name}.")

            return [
                normalize_record(row)
                for row in reader
            ]

    if extension == ".xlsx":
        workbook = load_workbook(
            path,
            read_only=True,
            data_only=True
        )

        try:
            sheet = None

            for sheet_name in workbook.sheetnames:
                if sheet_name.lower() == preferred_sheet.lower():
                    sheet = workbook[sheet_name]
                    break

            if sheet is None:
                sheet = workbook.active

            rows = sheet.iter_rows(values_only=True)

            try:
                headers = next(rows)
            except StopIteration:
                raise ValueError(f"The worksheet in {path.name} is empty.")

            if not headers or all(header is None for header in headers):
                raise ValueError(f"No column headers found in {path.name}.")

            normalized_headers = [
                normalize_header(header) if header is not None else None
                for header in headers
            ]

            records = []

            for row in rows:
                if all(value is None for value in row):
                    continue

                record = {
                    header: value
                    for header, value in zip(normalized_headers, row)
                    if header is not None
                }

                records.append(normalize_record(record))

            return records

        finally:
            workbook.close()

    raise ValueError(
        f"Unsupported input format: {extension}. "
        "Use .json, .csv, or .xlsx."
    )


def convert_parcel_file(input_file, output_file, capacity_override=None):
    """Convert parcel JSON, CSV, or XLSX into standard JSON."""
    from parcel import load_parcels

    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.exists():
        raise FileNotFoundError(f"Parcel file not found: {input_path}")

    extension = input_path.suffix.lower()

    if extension == ".json":
        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Parcel JSON must contain a JSON object.")

        parcels = data.get("parcels")
        capacity = capacity_override

        if capacity is None:
            capacity = data.get("capacity")

    else:
        parcels = read_spreadsheet(input_path, "parcels")

        capacities = {
            row["capacity"]
            for row in parcels
            if row.get("capacity") not in (None, "")
        }

        if len(capacities) > 1:
            raise ValueError(
                "Parcel spreadsheet contains inconsistent capacity values."
            )

        capacity = capacity_override

        if capacity is None and capacities:
            capacity = next(iter(capacities))

    if capacity is None:
        raise ValueError(
            "Courier capacity is missing. Add a capacity column "
            "or provide --capacity."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    normalized_parcels = []

    for index, row in enumerate(parcels, start=1):
        row = normalize_record(row)

        required = {"id", "priority", "value", "weight", "destination"}
        missing = required - row.keys()

        if missing:
            raise ValueError(
                f"Parcel row {index} is missing: "
                f"{', '.join(sorted(missing))}"
            )

        normalized_parcels.append({
            "id": str(row["id"]).strip(),
            "priority": to_integer(row["priority"], f"Priority in row {index}"),
            "value": to_number(row["value"], f"Value in row {index}"),
            "weight": to_integer(row["weight"], f"Weight in row {index}"),
            "destination": str(row["destination"]).strip()
        })

    capacity = to_integer(capacity, "Courier capacity")

    converted_data = {
        "capacity": capacity,
        "parcels": normalized_parcels
    }

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(converted_data, file, indent=4, ensure_ascii=False)

    # Validate the generated JSON before the planner uses it.
    load_parcels(output_path)

    return output_path


def convert_location_file(input_file, output_file, hub_override=None):
    """Convert road JSON, CSV, or XLSX into standard JSON."""
    from parcel import load_locations

    input_path = Path(input_file)
    output_path = Path(output_file)

    if not input_path.exists():
        raise FileNotFoundError(f"Location file not found: {input_path}")

    extension = input_path.suffix.lower()

    if extension == ".json":
        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Location JSON must contain a JSON object.")

        hub = hub_override or data.get("hub")
        locations = data.get("locations")
        roads = data.get("roads")

    else:
        records = read_spreadsheet(input_path, "roads")

        if not records:
            raise ValueError("The road spreadsheet contains no data rows.")

        hub_values = {
            str(row["hub"]).strip()
            for row in records
            if row.get("hub") not in (None, "")
        }

        if len(hub_values) > 1:
            raise ValueError("The road spreadsheet contains multiple hub values.")

        hub = hub_override or next(iter(hub_values), None)

        if not hub:
            raise ValueError(
                "The starting hub is missing. Provide --hub or add a hub column."
            )

        locations = [str(hub).strip()]
        roads = []

        for row_number, row in enumerate(records, start=2):
            required = {"from", "to", "distance"}
            missing = required - row.keys()

            if missing:
                raise ValueError(
                    f"Road spreadsheet row {row_number} is missing: "
                    f"{', '.join(sorted(missing))}"
                )

            source = str(row["from"]).strip()
            destination = str(row["to"]).strip()

            if not source or not destination:
                raise ValueError(
                    f"Road spreadsheet row {row_number} has an empty location."
                )

            roads.append([
                source,
                destination,
                row["distance"]
            ])

            if source not in locations:
                locations.append(source)

            if destination not in locations:
                locations.append(destination)

    if not hub:
        raise ValueError("Starting hub is missing.")

    normalized_roads = []

    for index, road in enumerate(roads, start=1):
        if not isinstance(road, (list, tuple)) or len(road) != 3:
            raise ValueError(f"Road {index} must have three values.")

        source, destination, distance = road

        normalized_roads.append([
            str(source).strip(),
            str(destination).strip(),
            to_number(distance, f"Distance in road {index}")
        ])

    hub = str(hub).strip()
    locations = [str(location).strip() for location in locations]
    roads = normalized_roads

    converted_data = {
        "hub": str(hub).strip(),
        "locations": locations,
        "roads": roads
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(converted_data, file, indent=4, ensure_ascii=False)

    # Validate the generated JSON before the planner uses it.
    load_locations(output_path)

    return output_path
