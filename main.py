"""Text-based console integration for the BurnFluid educational application."""

import csv
import io
import os
from contextlib import redirect_stdout

from burn_calculations import (
    collect_patient_data,
    display_estimation_results,
    estimate_burn_fluids,
    generate_safety_alerts,
    print_educational_disclaimer,
    validate_emirates_id,
    validate_fluid_given,
    validate_fluid_phase,
    validate_hours_since_burn,
    validate_inhalation_injury,
    validate_patient_age,
    validate_patient_name,
    validate_patient_weight,
    validate_tbsa,
)
from record_manager import (
    FIELDNAMES,
    check_duplicate_id,
    load_records,
    save_records,
    search_record,
    sort_records,
    view_records,
)


RECORDS_FILE = "burn_records.csv"


def convert_csv_inhalation_injury(value):
    """Convert saved True/False text safely while preserving Y/N support."""
    if isinstance(value, bool):
        return value

    if not isinstance(value, str):
        raise ValueError("Inhalation injury must be True, False, Y, or N.")

    normalized_value = value.strip().lower()
    if normalized_value == "true":
        return True
    if normalized_value == "false":
        return False
    if normalized_value == "y":
        return True
    if normalized_value == "n":
        return False

    raise ValueError("Inhalation injury must be True, False, Y, or N.")


def validate_loaded_record(record):
    """Validate one loaded record using the burn-calculation validators."""
    validate_emirates_id(record.get("emirates_id"))
    validate_patient_name(record.get("patient_name"))
    validate_patient_age(record.get("patient_age"))
    validate_patient_weight(record.get("patient_weight_kg"))
    validate_tbsa(record.get("tbsa_percent"))
    validate_hours_since_burn(record.get("hours_since_burn"))
    validate_fluid_given(record.get("fluid_given_ml"))
    validate_fluid_phase(record.get("fluid_phase"))
    inhalation_injury = convert_csv_inhalation_injury(
        record.get("inhalation_injury")
    )
    validate_inhalation_injury(inhalation_injury)


def inspect_csv_header():
    """Check the CSV header and return a warning if it is unsafe to overwrite."""
    with open(RECORDS_FILE, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        header = next(reader, None)

    if header is None:
        return "The CSV file is empty and has no header."
    if len(header) != len(set(header)):
        return "The CSV header contains duplicate column names."
    if header != FIELDNAMES:
        return "The CSV header does not match the required record schema."
    return None


def inspect_csv_rows():
    """Check raw CSV rows for extra columns and invalid patient inputs."""
    issues = []
    with open(RECORDS_FILE, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != FIELDNAMES:
            return ["The CSV header does not match the required record schema."]

        for row_number, row in enumerate(reader, start=2):
            if None in row:
                issues.append(
                    "Row {} contains extra CSV columns.".format(row_number)
                )
            try:
                validate_loaded_record(row)
            except (TypeError, ValueError, OverflowError) as error:
                issues.append(
                    "Row {} has invalid patient input: {}".format(
                        row_number, error
                    )
                )
    return issues


def load_saved_records():
    """Load records safely and report whether saving is allowed."""
    if not os.path.exists(RECORDS_FILE):
        print("No saved record file found. Starting with an empty record list.")
        return [], True

    try:
        issue = inspect_csv_header()
        row_issues = inspect_csv_rows()
    except (OSError, csv.Error, UnicodeError) as error:
        print("Error: Could not read '{}': {}".format(RECORDS_FILE, error))
        return None

    if row_issues:
        row_warning = " ".join(row_issues)
        issue = row_warning if issue is None else issue + " " + row_warning
    captured_output = io.StringIO()

    try:
        with redirect_stdout(captured_output):
            records = load_records(RECORDS_FILE)
    except (OSError, csv.Error, UnicodeError) as error:
        print("Error: Could not read '{}': {}".format(RECORDS_FILE, error))
        return None, False

    warning_text = captured_output.getvalue().strip()
    if warning_text:
        print(warning_text)
        issue = warning_text if issue is None else issue + " " + warning_text

    if issue is not None:
        print("Warning: Saved record issues detected.")
        print("Warning: The original CSV will not be overwritten until it is resolved.")

    invalid_record_count = 0
    for record_number, record in enumerate(records, start=1):
        try:
            validate_loaded_record(record)
        except (TypeError, ValueError, OverflowError) as error:
            invalid_record_count += 1
            print(
                "Warning: Invalid loaded patient record {}: {}".format(
                    record_number, error
                )
            )

    if invalid_record_count:
        issue = (
            "Invalid loaded patient records were detected."
            if issue is None
            else issue + " Invalid loaded patient records were detected."
        )
        print("Warning: The original CSV will not be overwritten until it is resolved.")

    if records:
        seen_ids = set()
        duplicate_ids = set()
        for record in records:
            emirates_id = record.get("emirates_id")
            if emirates_id in seen_ids:
                duplicate_ids.add(emirates_id)
            else:
                seen_ids.add(emirates_id)
        if duplicate_ids:
            print(
                "Warning: Duplicate Emirates IDs found in saved records: "
                + ", ".join(sorted(str(value) for value in duplicate_ids))
            )
            print("Warning: The original CSV will not be overwritten until it is resolved.")
            issue = "Duplicate Emirates IDs were detected." if issue is None else issue

    if issue is not None:
        return records, False
    print("Saved records loaded successfully.")
    return records, True


def build_record(patient_data, calculation_results):
    """Map calculation fields to the exact record-manager CSV fields."""
    status = calculation_results.get("status")
    if status == "error":
        return None

    return {
        "emirates_id": patient_data["emirates_id"],
        "patient_name": patient_data["patient_name"],
        "patient_age": patient_data["patient_age"],
        "patient_weight_kg": patient_data["patient_weight_kg"],
        "tbsa_percent": patient_data["tbsa_percent"],
        "hours_since_burn": patient_data["hours_since_burn"],
        "fluid_given_ml": patient_data["fluid_given_ml"],
        "fluid_phase": patient_data["fluid_phase"],
        "inhalation_injury": patient_data["inhalation_injury"],
        "total_fluid_ml": calculation_results.get("illustrative_24h_volume_ml"),
        "phase_target_ml": calculation_results.get("current_phase_target_ml"),
        "remaining_fluid_ml": calculation_results.get(
            "remaining_current_phase_ml"
        ),
        "estimated_rate_ml_hr": calculation_results.get(
            "illustrative_average_hourly_rate_ml_per_hour"
        ),
        "current_phase": calculation_results.get("current_phase"),
    }


def add_new_case(records):
    """Collect, calculate, and add one valid educational case."""
    try:
        patient_data = collect_patient_data()
    except (EOFError, KeyboardInterrupt):
        print("\nInput cancelled. No case was added.")
        return

    if patient_data is None:
        print("Input cancelled. No case was added.")
        return

    emirates_id = patient_data["emirates_id"]
    if check_duplicate_id(records, emirates_id):
        print(
            "Duplicate Emirates ID. This fictional patient is already in the record list."
        )
        return

    calculation_results = estimate_burn_fluids(patient_data)
    safety_alerts = generate_safety_alerts(patient_data, calculation_results)
    display_estimation_results(
        patient_data, calculation_results, safety_alerts
    )

    record = build_record(patient_data, calculation_results)
    if record is None:
        print("This case has error status and was not saved to the record list.")
        return

    records.append(record)
    print("The case was added to the unsaved record list.")
    if calculation_results.get("status") == "review":
        print(
            "Unavailable values are preserved as unavailable; "
            "this record is not a clinical recommendation."
        )


def search_by_emirates_id(records):
    """Search records after validating the fictional Emirates ID."""
    try:
        emirates_id = input(
            "Fictional Emirates ID (784-0000-0000001-0): "
        ).strip()
        validated_id = validate_emirates_id(emirates_id)
    except (EOFError, KeyboardInterrupt):
        print("\nSearch cancelled.")
        return
    except (TypeError, ValueError) as error:
        print("Invalid Emirates ID: {}".format(error))
        return

    record = search_record(records, validated_id)
    if record is None:
        print("No patient record found for that Emirates ID.")
        return
    view_records([record])


def print_menu():
    """Print the numbered application menu."""
    print("\n=== BurnFluid Educational Console ===")
    print("1. New Simulated Burn Case")
    print("2. View Saved Patient Records")
    print("3. Search Patient by Emirates ID")
    print("4. Sort Records by TBSA (highest to lowest)")
    print("5. Save and Exit")


def main():
    """Run the menu and coordinate existing modules."""
    print_educational_disclaimer()

    loaded = load_saved_records()
    if loaded is None:
        return
    records, overwrite_allowed = loaded

    unsaved_changes = False
    while True:
        print_menu()
        try:
            choice = input("Choose 1-5: ").strip()
        except EOFError:
            print("\nEnd of input received.")
            if unsaved_changes:
                print("Unsaved records were not saved.")
            return
        except KeyboardInterrupt:
            print("\nProgram interrupted.")
            if unsaved_changes:
                print("Unsaved records were not saved.")
            return

        if choice == "1":
            previous_count = len(records)
            add_new_case(records)
            if len(records) > previous_count:
                unsaved_changes = True
        elif choice == "2":
            view_records(records)
        elif choice == "3":
            if not records:
                print("No patient records to search.")
            else:
                search_by_emirates_id(records)
        elif choice == "4":
            if not records:
                print("No patient records to sort.")
            else:
                records = sort_records(records, descending=True)
                view_records(records)
                unsaved_changes = True
        elif choice == "5":
            if not overwrite_allowed:
                print(
                    "Save blocked. Correct the original CSV issue before "
                    "overwriting the file."
                )
                continue
            try:
                saved = save_records(records, RECORDS_FILE)
            except (OSError, csv.Error) as error:
                print("Error: Could not save '{}': {}".format(RECORDS_FILE, error))
                continue
            if saved:
                print("Records saved successfully to '{}'. Goodbye.".format(RECORDS_FILE))
                return
            print("Records were not saved. Unsaved records remain in this session.")
        else:
            print("Invalid menu choice. Enter a number from 1-5.")


if __name__ == "__main__":
    main()
