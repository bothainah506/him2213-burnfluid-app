import csv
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
    if value is None:
        return True
    if isinstance(value, str) and value.strip().lower() in ("", "none", "null", "nan"):
        return True
    return False


def _parse_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        val = value.strip().lower()
        if val in ("true", "1", "yes"):
            return True
        if val in ("false", "0", "no"):
            return False
    raise ValueError(f"Invalid boolean value: {value!r}")


def _parse_int(value):
    if _is_missing_or_none(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Invalid integer value: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value != value:  # NaN check
            return None
        return int(value)
    if isinstance(value, str):
        text = value.strip()
        return int(text)
    raise ValueError(f"Invalid integer value: {value!r}")


def _parse_float(value):
    if _is_missing_or_none(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"Invalid float value: {value!r}")
    if isinstance(value, (int, float)):
        num = float(value)
        return None if num != num else num
    if isinstance(value, str):
        text = value.strip()
        num = float(text)
        return None if num != num else num
    raise ValueError(f"Invalid float value: {value!r}")


def _normalize_record(record):
    """Validate a record dict and normalize field types while preserving None vs 0."""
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

    if not normalized["emirates_id"]:
        raise ValueError("emirates_id is required and cannot be empty.")

    return normalized


def _format_csv_value(value):
    """Convert Python values safely for CSV writing without losing None."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "True" if value else "False"
    return str(value)


def save_records(records, filename="burn_records.csv"):
    """Safely save patient records to CSV using a temp file and atomic replacement."""
    if not isinstance(records, list) or not filename:
        return False

    prepared_rows = []
    try:
        for rec in records:
            clean_rec = _normalize_record(rec)
            row = {field: _format_csv_value(clean_rec.get(field)) for field in FIELDNAMES}
            prepared_rows.append(row)

        parent_dir = os.path.dirname(os.path.abspath(filename))
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        tmp_path = f"{filename}.tmp"
        with open(tmp_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(prepared_rows)

        os.replace(tmp_path, filename)
        return True
    except Exception:
        tmp_path = f"{filename}.tmp"
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        return False


def load_records(filename="burn_records.csv"):
    """Load patient records from CSV and restore exact types (None preserved)."""
    if not filename or not os.path.exists(filename):
        return []

    records = []
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for row in reader:
                if not row:
                    continue
                cleaned = _normalize_record(row)
                records.append(cleaned)
        return records
    except Exception:
        return []


def check_duplicate_id(records, emirates_id):
    """Return True if emirates_id already exists in records, else False."""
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
    """Return matching patient record dict by emirates_id, or None if not found."""
    if not records or not emirates_id:
        return None

    target_id = str(emirates_id).strip()
    for rec in records:
        if isinstance(rec, dict) and str(rec.get("emirates_id", "")).strip() == target_id:
            return rec
    return None


def sort_records(records, descending=True):
    """Sort patient records by tbsa_percent (None values placed at the end)."""
    if not records:
        return []

    def _sort_key(item):
        val = item.get("tbsa_percent", None) if isinstance(item, dict) else None
        parsed = _parse_float(val)
        if parsed is None:
            # Push None to the end regardless of sort direction
            return (1, float("inf") if descending else float("-inf"))
        return (0, parsed)

    return sorted(records, key=_sort_key, reverse=descending)


def _fmt_display_num(value, suffix=""):
    parsed = _parse_float(value)
    if parsed is None:
        return "N/A"
    return f"{parsed}{suffix}"


def view_records(records):
    """Print formatted patient burn records to the console."""
    if not records:
        print("No patient burn records found.")
        return

    print("\n--- Patient Burn Records ---")
    for idx, rec in enumerate(records, start=1):
        if not isinstance(rec, dict):
            continue
        eid = rec.get("emirates_id", "N/A")
        name = rec.get("patient_name", "N/A")
        age_val = _parse_int(rec.get("patient_age"))
        age_str = str(age_val) if age_val is not None else "N/A"
        weight_str = _fmt_display_num(rec.get("patient_weight_kg"), " kg")
        tbsa_str = _fmt_display_num(rec.get("tbsa_percent"), "%")
        hours_str = _fmt_display_num(rec.get("hours_since_burn"))
        given_str = _fmt_display_num(rec.get("fluid_given_ml"), " mL")
        total_str = _fmt_display_num(rec.get("total_fluid_ml"), " mL")
        rem_str = _fmt_display_num(rec.get("remaining_fluid_ml"), " mL")
        rate_str = _fmt_display_num(rec.get("estimated_rate_ml_hr"), " mL/hr")
        phase = rec.get("current_phase") or rec.get("fluid_phase") or "N/A"
        inhal = rec.get("inhalation_injury", False)

        print(
            f"{idx}. ID: {eid} | Name: {name} | Age: {age_str} | "
            f"Weight: {weight_str} | TBSA: {tbsa_str} | Hours: {hours_str} | "
            f"Given: {given_str} | Total: {total_str} | Remaining: {rem_str} | "
            f"Rate: {rate_str} | Phase: {phase} | Inhalation: {inhal}"
        )
