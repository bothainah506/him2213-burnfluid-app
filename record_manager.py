import csv

FIELDNAMES = [
    "emirates_id",
    "patient_name",
    "patient_age",
    "patient_weight_kg",
    "tbsa_percent",
    "hours_since_burn",
    "fluid_given_ml",
    "fluid_phase",
    "inhalation_injury",
    "total_fluid_ml",
    "phase_target_ml",
    "remaining_fluid_ml",
    "estimated_rate_ml_hr",
    "current_phase",
]

FLOAT_FIELDS = [
    "patient_weight_kg",
    "tbsa_percent",
    "hours_since_burn",
    "fluid_given_ml",
    "total_fluid_ml",
    "phase_target_ml",
    "remaining_fluid_ml",
    "estimated_rate_ml_hr",
]


def _parse_bool(value):
    """Convert CSV/input value into a genuine Python boolean."""
    if isinstance(value, bool):
        return value
    cleaned = str(value).strip().lower()
    if cleaned in {"true", "1", "yes", "y"}:
        return True
    if cleaned in {"false", "0", "no", "n", ""}:
        return False
    raise ValueError(f"Invalid boolean value: {value}")


def _parse_age(value):
    """Convert age to int when possible, or float if decimal."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return int(value) if float(value).is_integer() else float(value)
    text = str(value).strip()
    num = float(text)
    return int(num) if num.is_integer() else num


def save_records(records, filename="burn_records.csv"):
    """Save a list of patient record dictionaries to a CSV file."""
    try:
        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            for record in records:
                row = {
                    "emirates_id": str(record.get("emirates_id", "")).strip(),
                    "patient_name": str(record.get("patient_name", "")).strip(),
                    "patient_age": _parse_age(record.get("patient_age", 0)),
                    "patient_weight_kg": float(record.get("patient_weight_kg", 0.0)),
                    "tbsa_percent": float(record.get("tbsa_percent", 0.0)),
                    "hours_since_burn": float(record.get("hours_since_burn", 0.0)),
                    "fluid_given_ml": float(record.get("fluid_given_ml", 0.0)),
                    "fluid_phase": str(record.get("fluid_phase", "")).strip(),
                    "inhalation_injury": _parse_bool(record.get("inhalation_injury", False)),
                    "total_fluid_ml": float(record.get("total_fluid_ml", 0.0)),
                    "phase_target_ml": float(record.get("phase_target_ml", 0.0)),
                    "remaining_fluid_ml": float(record.get("remaining_fluid_ml", 0.0)),
                    "estimated_rate_ml_hr": float(record.get("estimated_rate_ml_hr", 0.0)),
                    "current_phase": str(record.get("current_phase", "")).strip(),
                }
                writer.writerow(row)
        return True
    except (OSError, ValueError, TypeError) as error:
        print(f"Error saving records: {error}")
        return False


def load_records(filename="burn_records.csv"):
    """Load patient records from CSV and preserve numeric and boolean types."""
    loaded_records = []
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    patient = {
                        "emirates_id": row["emirates_id"].strip(),
                        "patient_name": row["patient_name"].strip(),
                        "patient_age": _parse_age(row["patient_age"]),
                        "patient_weight_kg": float(row["patient_weight_kg"].strip()),
                        "tbsa_percent": float(row["tbsa_percent"].strip()),
                        "hours_since_burn": float(row["hours_since_burn"].strip()),
                        "fluid_given_ml": float(row["fluid_given_ml"].strip()),
                        "fluid_phase": row["fluid_phase"].strip(),
                        "inhalation_injury": _parse_bool(row["inhalation_injury"]),
                        "total_fluid_ml": float(row["total_fluid_ml"].strip()),
                        "phase_target_ml": float(row["phase_target_ml"].strip()),
                        "remaining_fluid_ml": float(row["remaining_fluid_ml"].strip()),
                        "estimated_rate_ml_hr": float(row["estimated_rate_ml_hr"].strip()),
                        "current_phase": row["current_phase"].strip(),
                    }
                    loaded_records.append(patient)
                except (KeyError, ValueError, AttributeError, TypeError):
                    print("Skipping a row with invalid or missing fields.")
    except FileNotFoundError:
        return []
    except OSError as error:
        print(f"Error reading file: {error}")
        return []
    return loaded_records


def check_duplicate_id(records, emirates_id):
    """Return True if emirates_id already exists in records using a set."""
    target_id = str(emirates_id).strip()
    seen_ids = {str(item.get("emirates_id", "")).strip() for item in records}
    return target_id in seen_ids


def view_records(records):
    """Print all patient records cleanly to the console."""
    if not records:
        print("\nNo patient records found.")
        return
    print("\n--- Patient Burn Records ---")
    for idx, rec in enumerate(records, start=1):
        print(
            f"{idx}. ID: {rec['emirates_id']} | Name: {rec['patient_name']} | "
            f"Age: {rec['patient_age']} | Weight: {rec['patient_weight_kg']} kg | "
            f"TBSA: {rec['tbsa_percent']}% | Hours: {rec['hours_since_burn']} | "
            f"Given: {rec['fluid_given_ml']} mL | Total: {rec['total_fluid_ml']} mL | "
            f"Remaining: {rec['remaining_fluid_ml']} mL | Rate: {rec['estimated_rate_ml_hr']} mL/hr | "
            f"Phase: {rec['current_phase']} ({rec['fluid_phase']}) | "
            f"Inhalation Injury: {rec['inhalation_injury']}"
        )


def search_record(records, emirates_id):
    """Find and return a single patient record matching emirates_id, or None."""
    target_id = str(emirates_id).strip()
    for record in records:
        if str(record.get("emirates_id", "")).strip() == target_id:
            return record
    return None


def sort_records(records, descending=True):
    """Sort patient records by tbsa_percent (highest to lowest by default)."""
    return sorted(
        records,
        key=lambda item: float(item.get("tbsa_percent", 0.0)),
        reverse=descending,
    )
