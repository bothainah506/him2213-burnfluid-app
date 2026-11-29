import csv
import math
import os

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

INT_FIELDS = {"patient_age"}
FLOAT_FIELDS = {
    "patient_weight_kg",
    "tbsa_percent",
    "hours_since_burn",
    "fluid_given_ml",
    "total_fluid_ml",
    "phase_target_ml",
    "remaining_fluid_ml",
    "estimated_rate_ml_hr",
}
BOOL_FIELDS = {"inhalation_injury"}


def _is_missing_or_none(value):
    # Check if value is missing or represents None
    if value is None:
        return True
    if isinstance(value, str) and value.strip().lower() in ("", "none", "null", "nan"):
        return True
    return False


def _parse_bool(value):
    # Support bool, numeric, and True/False/Yes/No/Y/N strings
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"Non-finite boolean value: {value!r}")
        return bool(value)
    if isinstance(value, str):
        val = value.strip().lower()
        if val in ("true", "1", "yes", "y"):
            return True
        if val in ("false", "0", "no", "n"):
            return False
    raise ValueError(f"Invalid boolean value: {value!r}")


def _parse_int(value):
    # Parse whole integer values and reject fractional or non-finite numbers
    if _is_missing_or_none(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Invalid integer value: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer():
            raise ValueError(f"Invalid integer value: {value!r}")
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        try:
            return int(text)
        except ValueError:
            num = float(text)
            if not math.isfinite(num) or not num.is_integer():
                raise ValueError(f"Invalid integer value: {value!r}")
            return int(num)
    raise ValueError(f"Invalid integer value: {value!r}")


def _parse_float(value):
    # Parse finite float values and keep None for unavailable results
    if _is_missing_or_none(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Invalid float value: {value!r}")
    if isinstance(value, (int, float)):
        num = float(value)
        if not math.isfinite(num):
            raise ValueError(f"Non-finite float value: {value!r}")
        return num
    if isinstance(value, str):
        text = value.strip()
        num = float(text)
        if not math.isfinite(num):
            raise ValueError(f"Non-finite float value: {value!r}")
        return num
    raise ValueError(f"Invalid float value: {value!r}")


def _validate_required_fields(normalized):
    # Validate required patient fields and sensible positive ranges
    if not normalized["emirates_id"]:
        raise ValueError("emirates_id is required.")
    if not normalized["patient_name"]:
        raise ValueError("patient_name is required.")
    if normalized["patient_age"] is not None and normalized["patient_age"] <= 0:
        raise ValueError("patient_age must be greater than 0.")
    if normalized["patient_weight_kg"] is not None and normalized["patient_weight_kg"] <= 0:
        raise ValueError("patient_weight_kg must be greater than 0.")
    if normalized["tbsa_percent"] is not None and not (0 <= normalized["tbsa_percent"] <= 100):
        raise ValueError("tbsa_percent must be between 0 and 100.")
    if normalized["hours_since_burn"] is not None and normalized["hours_since_burn"] < 0:
        raise ValueError("hours_since_burn cannot be negative.")
    if normalized["fluid_given_ml"] is not None and normalized["fluid_given_ml"] < 0:
        raise ValueError("fluid_given_ml cannot be negative.")


def _normalize_record(record):
    # Normalize a record dictionary and enforce types
    if not isinstance(record, dict):
        raise TypeError("Each record must be a dictionary.")

    normalized = {}
    for field in FIELDNAMES:
        raw_val = record.get(field, None)

        if field in BOOL_FIELDS:
            if _is_missing_or_none(raw_val):
                normalized[field] = False
            else:
                normalized[field] = _parse_bool(raw_val)
        elif field in INT_FIELDS:
            normalized[field] = _parse_int(raw_val)
        elif field in FLOAT_FIELDS:
            normalized[field] = _parse_float(raw_val)
        else:
            if raw_val is None:
                normalized[field] = ""
            else:
                normalized[field] = str(raw_val).strip()

    _validate_required_fields(normalized)
    return normalized


def _format_csv_value(value):
    # Format values safely for CSV output
    if value is None:
        return ""
    if isinstance(value, bool):
        return "True" if value else "False"
    return str(value)


def save_records(records, filename="burn_records.csv"):
    # Validate all records first, write to a temp file, then atomically replace target
    if not isinstance(records, list) or not filename:
        return False

    prepared_rows = []
    tmp_path = f"{filename}.tmp"
    try:
        for rec in records:
            clean_rec = _normalize_record(rec)
            row = {field: _format_csv_value(clean_rec.get(field)) for field in FIELDNAMES}
            prepared_rows.append(row)

        parent_dir = os.path.dirname(os.path.abspath(filename))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(tmp_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(prepared_rows)

        os.replace(tmp_path, filename)
        return True
    except Exception as exc:
        print(f"Warning: Failed to save records to '{filename}': {exc}")
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        return False


def load_records(filename="burn_records.csv"):
    # Load valid records row by row, warn on invalid rows, and report file read errors
    if not filename or not os.path.exists(filename):
        return []

    records = []
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row_num, row in enumerate(reader, start=2):
                if not row:
                    continue
                try:
                    cleaned = _normalize_record(row)
                    records.append(cleaned)
                except Exception as row_err:
                    print(f"Warning: Skipping invalid row {row_num} in '{filename}': {row_err}")
        return records
    except OSError as file_err:
        print(f"Error: Could not read '{filename}': {file_err}")
        raise


def check_duplicate_id(records, emirates_id):
    # Check duplicate Emirates ID using a set
    if not records or not emirates_id:
        return False

    target_id = str(emirates_id).strip()
    existing_ids = {
        str(rec.get("emirates_id", "")).strip()
        for rec in records
        if isinstance(rec, dict) and rec.get("emirates_id") is not None
    }
    return target_id in existing_ids


def search_record(records, emirates_id):
    # Find and return matching patient record dict by Emirates ID
    if not records or not emirates_id:
        return None

    target_id = str(emirates_id).strip()
    for rec in records:
        if isinstance(rec, dict) and str(rec.get("emirates_id", "")).strip() == target_id:
            return rec
    return None


def sort_records(records, descending=True):
    # Sort valid TBSA values and place None/missing TBSA at the end in both directions
    if not records:
        return []

    valid_items = []
    none_items = []

    for item in records:
        val = item.get("tbsa_percent", None) if isinstance(item, dict) else None
        parsed = _parse_float(val)
        if parsed is None:
            none_items.append(item)
        else:
            valid_items.append((parsed, item))

    valid_items.sort(key=lambda pair: pair[0], reverse=bool(descending))
    sorted_valid = [pair[1] for pair in valid_items]
    return sorted_valid + none_items


def _fmt_display_num(value, suffix=""):
    # Display None as 'Unavailable' without units, and numeric values with optional unit
    parsed = _parse_float(value)
    if parsed is None:
        return "Unavailable"
    return f"{parsed}{suffix}"


def view_records(records):
    # Print educational reminder and formatted patient records to the console
    print(
        "\n[Educational Use Only - Fictional/Simulated Data] "
        "Not for clinical decision-making."
    )
    if not records:
        print("No patient burn records found.")
        return

    print("--- Patient Burn Records ---")
    for idx, rec in enumerate(records, start=1):
        if not isinstance(rec, dict):
            continue
        eid = rec.get("emirates_id") or "Unavailable"
        name = rec.get("patient_name") or "Unavailable"
        age_val = _parse_int(rec.get("patient_age"))
        age_str = str(age_val) if age_val is not None else "Unavailable"
        weight_str = _fmt_display_num(rec.get("patient_weight_kg"), " kg")
        tbsa_str = _fmt_display_num(rec.get("tbsa_percent"), "%")
        hours_str = _fmt_display_num(rec.get("hours_since_burn"), " hrs")
        given_str = _fmt_display_num(rec.get("fluid_given_ml"), " mL")
        total_str = _fmt_display_num(rec.get("total_fluid_ml"), " mL")
        rem_str = _fmt_display_num(rec.get("remaining_fluid_ml"), " mL")
        rate_str = _fmt_display_num(rec.get("estimated_rate_ml_hr"), " mL/hr")
        phase = rec.get("current_phase") or rec.get("fluid_phase") or "Unavailable"
        inhal = rec.get("inhalation_injury", False)

        print(
            f"{idx}. ID: {eid} | Name: {name} | Age: {age_str} | "
            f"Weight: {weight_str} | TBSA: {tbsa_str} | Hours: {hours_str} | "
            f"Given: {given_str} | Total: {total_str} | Remaining: {rem_str} | "
            f"Rate: {rate_str} | Phase: {phase} | Inhalation: {inhal}"
        )
