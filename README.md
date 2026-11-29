# BurnFluid - Burn Fluid Resuscitation Support Tool

## 1. Project Information

- Course: HIM 2213 - Intermediate Programming
- Semester: Fall 202610
- CRN: 12794
- Project Type: Python Console Application
- Team Members: Bothainah Mohamed and Shamma
- Development Environment: GitHub Codespaces
- Version Control: GitHub

## 2. Project Overview

BurnFluid is a Python-based educational console application that demonstrates burn fluid estimation for fictional adult patients with major burns.

The application uses patient input validation, structured dictionaries, an illustrative calculation formula, educational safety alerts, CSV record management, searching, sorting, and a numbered text menu.

## 3. Problem and Purpose

Manual burn fluid calculations may involve calculation errors, inconsistent measurement units, and confusion about the time elapsed since injury.

BurnFluid provides a structured fictional-data demonstration that validates input, calculates an illustrative estimate, organizes saved patient records, and prevents malformed records from being overwritten.

## 4. Intended Users

The intended users in the simulated healthcare scenario are:

- Emergency Department physicians
- Emergency Department nurses
- Burn Unit healthcare professionals
- Healthcare students

The application is designed for educational simulation only.

## 5. Main Features

### Implemented Calculation Features

- Fictional adult patient data collection through `collect_patient_data()` in `burn_calculations.py`
- Patient input validation in `burn_calculations.py`
- Educational first 24-hour fluid estimation through `estimate_burn_fluids()`
- Fluid administration phase identification
- Remaining phase volume calculation
- Remaining phase time calculation
- Educational hourly fluid estimation
- Unknown fluid phase detection
- Fluid phase mismatch detection
- Excess recorded fluid volume detection
- Educational inhalation injury alerts
- Floating-point boundary protection
- Formatted console results display through `display_estimation_results()`

### Implemented Record Features

- A numbered text menu in `main.py`
- New fictional patient creation and calculation
- Duplicate Emirates ID rejection through `check_duplicate_id()` in `record_manager.py`
- Viewing records through `view_records()` in `record_manager.py`
- Searching by fictional Emirates ID through `search_record()` in `record_manager.py`
- Sorting TBSA from highest to lowest through `sort_records()` in `record_manager.py`
- Loading records through `load_records()` in `record_manager.py`
- Saving records through `save_records()` in `record_manager.py`
- CSV header, patient input, duplicate ID, and invalid row protection in `main.py`
- Preservation of unavailable calculation values as `None`
- Review-required cases that keep unavailable results and remain clearly educational

## 6. Project File Structure

| File | Purpose | Status |
|---|---|---|
| `burn_calculations.py` | Patient input, validation, calculation, safety alerts, and result display | Implemented |
| `record_manager.py` | Record normalization, CSV storage, searching, sorting, duplicate detection, and display | Implemented |
| `main.py` | Main menu, module integration, CSV reload validation, record mapping, and overwrite protection | Implemented |
| `burn_records.csv` | Fictional patient records saved by the application | Generated only when records are saved |
| `prompt_log.txt` | AI prompt summaries and development outcomes | Existing project file |
| `README.md` | Project documentation | Updated |

## 7. How to Run

Python 3 is required.

Run the full application from the project folder:

    python main.py

The application starts with an educational disclaimer. If `burn_records.csv` does not exist, the application begins with an empty record list. The CSV file is generated when the user chooses Save and Exit and saving succeeds.

Only fictional patient data must be entered.

## 8. Required Programming Concepts

| Programming Concept | Actual Implementation |
|---|---|
| Variables and data types | `int` is used for `patient_age` in `validate_patient_age()` in `burn_calculations.py` and `_parse_int()` in `record_manager.py`. `float` is used for `patient_weight_kg`, `tbsa_percent`, `hours_since_burn`, and `fluid_given_ml` in `validate_patient_weight()`, `validate_tbsa()`, `validate_hours_since_burn()`, and `validate_fluid_given()` in `burn_calculations.py`. `str` is used for the Emirates ID and patient name in `validate_emirates_id()` and `validate_patient_name()`, and for fluid phase in `validate_fluid_phase()`. `bool` is used for inhalation injury in `validate_inhalation_injury()` in `burn_calculations.py` and for CSV record values in `_parse_bool()` in `record_manager.py`. |
| Strings and string methods | `validate_emirates_id()`, `validate_patient_name()`, and `validate_fluid_phase()` in `burn_calculations.py` strip or normalize text; menu input is handled in `main()` in `main.py` |
| Conditional statements | Validation branches in `validate_patient_age()` and `validate_tbsa()` in `burn_calculations.py`; menu branches in `main()` in `main.py` |
| For loops | `estimate_burn_fluids()` in `burn_calculations.py` checks each required key and each calculated value. `generate_safety_alerts()` checks required keys and field validators. `display_estimation_results()` prints result fields and safety alerts. `_normalize_record()` and `save_records()` process CSV fields and records in `record_manager.py`. `inspect_csv_rows()` and `load_saved_records()` process loaded rows and duplicate IDs in `main.py`. |
| While loops | `get_valid_emirates_id()`, `get_valid_patient_name()`, `get_valid_patient_age()`, `get_valid_patient_weight()`, `get_valid_tbsa()`, `get_valid_hours_since_burn()`, `get_valid_fluid_given()`, `get_valid_fluid_phase()`, and `get_valid_inhalation_injury()` repeat prompts in `burn_calculations.py`. `main()` keeps the application menu running in `main.py`. |
| Lists | Safety alerts returned by `generate_safety_alerts()` in `burn_calculations.py`; record lists used by `view_records()` and `sort_records()` in `record_manager.py` |
| Dictionaries | Patient dictionaries in `collect_patient_data()` and `estimate_burn_fluids()` in `burn_calculations.py`; CSV record dictionaries in `_normalize_record()` and `save_records()` in `record_manager.py` |
| Functions with parameters and return useful values | `validate_emirates_id(emirates_id)` returns a valid stripped ID; `validate_patient_weight(patient_weight_kg)` returns a valid float; `estimate_burn_fluids(patient_data)` returns a calculation-results dictionary; `generate_safety_alerts(patient_data, calculation_results)` returns a list of alerts; `search_record(records, emirates_id)` returns a matching record or `None`; `sort_records(records, descending=True)` returns a sorted list; all are in the source files shown in this table |
| Try and exception handling | Input and type validation in `estimate_burn_fluids()` in `burn_calculations.py`; CSV and menu error handling in `load_saved_records()` and `main()` in `main.py` |
| File handling | `load_records()` and `save_records()` in `record_manager.py`; CSV reload validation in `inspect_csv_header()` and `inspect_csv_rows()` in `main.py` |

## 9. Main Calculation Functions

| Function | Purpose |
|---|---|
| `collect_patient_data()` | Collects and validates fictional patient information |
| `estimate_burn_fluids()` | Calculates the educational estimate and available or unavailable phase values |
| `generate_safety_alerts()` | Generates educational warnings based on patient and estimate data |
| `display_estimation_results()` | Displays the fictional patient summary, calculation status, results, and alerts |
| `is_at_or_below_classroom_time_threshold()` | Checks the fixed floating-point classroom boundary |

## 10. Advanced Programming Concepts

### Tuples or Sets

- `check_duplicate_id()` in `record_manager.py` builds a set of existing Emirates IDs and checks for a duplicate.
- `load_saved_records()` in `main.py` uses sets in `seen_ids` and `duplicate_ids` to detect duplicate IDs in the loaded CSV.
- `generate_safety_alerts()` in `burn_calculations.py` uses tuples to hold required field names and supported field choices.

### Searching or Sorting

- `search_record(records, emirates_id)` in `record_manager.py` searches a record list and returns the matching dictionary.
- `sort_records(records, descending=True)` in `record_manager.py` separates missing TBSA values and sorts valid TBSA values from highest to lowest.
- `main.search_by_emirates_id(records)` and `main.main()` use these functions in the console menu.

### Additional Code Quality and Data Protection Features

- CSV schema normalization and atomic file replacement: `_normalize_record()` and `save_records()` in `record_manager.py`
- Safe CSV reload validation and overwrite protection: `inspect_csv_header()`, `inspect_csv_rows()`, `validate_loaded_record()`, and `load_saved_records()` in `main.py`
- Safe CSV Boolean conversion: `convert_csv_inhalation_injury()` in `main.py` converts saved `True` and `False` text without using `bool()` on an arbitrary string

## 11. Team Contributions

### Bothainah Mohamed - Team Leader

GitHub Username: bothainah506

Responsibilities:

- Team leadership
- Calculation module implementation
- Patient input and value validation
- Educational safety alerts
- Floating-point boundary testing
- Main application integration in `main.py`
- Verification of the integrated console workflow

### Shamma - Team Member

GitHub Username: shamma905

Responsibilities:

- Record management implementation
- CSV save and load handling
- Searching and sorting
- Duplicate Emirates ID detection
- CSV value normalization

## 12. Testing and Debugging

The burn calculation module was tested using nine fictional patient scenarios.

| Test | Scenario | Result |
|---|---|---|
| 01 | Valid first-phase calculation | Pass |
| 02 | Invalid input and recovery | Pass |
| 03 | Unknown fluid phase | Pass |
| 04 | Fluid phase mismatch | Pass |
| 05 | Excess recorded fluid volume | Pass |
| 06 | Inhalation injury alert | Pass |
| 07 | Valid second-phase calculation | Pass |
| 08 | Time boundary and numerical safeguard | Pass |
| 09 | Exact floating-point boundary at 23.9 hours | Pass |

Individual module testing results:

- Total tests: 9
- Passed: 9
- Failed: 0

The floating-point boundary fix uses `math.isclose()` with a small fixed absolute tolerance in `is_at_or_below_classroom_time_threshold()` in `burn_calculations.py`. This prevents a 23.9-hour subtraction result from being missed by a direct decimal comparison while keeping the classroom-only safeguard separate from any clinical threshold.

The CSV reload bug was fixed in `main.py`. `record_manager.py` saves `inhalation_injury` as `True` or `False`, but the calculation validator accepts Boolean values or Y/N strings. `convert_csv_inhalation_injury()` now converts saved `True` and `False` text to actual Boolean values without using `bool()` on an arbitrary string. It still accepts Y/N values and rejects missing or invalid values.

### Integration Testing

#### Manually Verified Integration Scenarios

The following console integration scenarios are documented as successful manual test coverage:

- Startup when no saved record file exists
- Creation of a fictional patient and successful educational calculation
- Viewing patient records
- Searching for a record by fictional Emirates ID
- Sorting records by TBSA from highest to lowest
- Rejection of a duplicate Emirates ID
- Saving records to CSV and exiting
- Restarting and successfully reloading saved records
- Invalid menu choices `9` and `abc`

#### Automated Tests

Temporary automated testing was used for save, reload, search, and save-again behavior with a temporary CSV file:

- A temporary CSV successfully saved and reloaded two fictional records with `True` and `False` inhalation injury values.
- A temporary reload successfully found both fictional Emirates IDs.
- Saving the reloaded records and loading them again succeeded.
- A temporary CSV containing an invalid inhalation injury value was detected by the reload validation and did not allow overwrite.
- These temporary tests used temporary files and did not modify the project CSV or Python files.

## 13. AI-Assisted Development

ChatGPT and GitHub Copilot were used to support development, debugging, and documentation.

The AI-assisted development process is documented in `prompt_log.txt`.

AI-generated suggestions were reviewed and tested before acceptance.

## 14. Educational Disclaimer

BurnFluid is an educational simulation tool and is not intended for clinical use.

The illustrative calculations, educational alerts, and numerical safeguards must not be interpreted as clinical treatment recommendations.

The application does not replace professional clinical judgment or approved hospital treatment protocols.

All patient information must be fictional.

## 15. Project Status

Implementation is complete.

The calculation module, record management module, and `main.py` console integration are implemented. The application has completed documented integration testing for startup, patient creation, record viewing, Emirates ID searching, TBSA sorting, duplicate rejection, CSV saving and reloading, and invalid menu input.
