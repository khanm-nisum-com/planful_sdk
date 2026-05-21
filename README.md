# Planful Python SDK

A Python SDK for interacting with Planful's Structured and Dynamic Planning APIs. This SDK provides a unified interface for authentication, data loads, report execution, model calculations, data exports, and more.

## Table of Contents
- [Installation](#installation)
- [Authentication](#authentication)
- [Usage](#usage)
  - [Client Initialization](#client-initialization)
  - [Structured Planning API](#structured-planning-api)
    - [Data Loads](#data-loads)
    - [Transfer Data](#transfer-data)
    - [Reports](#reports)
    - [GL Data](#gl-data)
    - [Hierarchies & Segments](#hierarchies--segments)
  - [Dynamic Planning API](#dynamic-planning-api)
    - [Analytical Model](#analytical-model)
    - [External Source Model (ESM)](#external-source-model-esm)
- [Error Handling](#error-handling)
- [Utilities](#utilities)
- [Contributing](#contributing)
- [License](#license)

---

## Installation

Clone this repository and install dependencies:

```bash
pip install -r requirements.txt
```

## Authentication

The SDK supports both Structured and Dynamic Planning authentication:
- **Structured Planning**: Use `access_id` and `access_key`.
- **Dynamic Planning**: Use `access_token`.
- Platform APIs are not supported at the moment and will be added

## Usage

### Client Initialization

```python
from planful_sdk.client import PlanfulClient

# Structured Planning
client = PlanfulClient(
    base_url="https://demo.planful.com",
    access_id="your_access_id",
    access_key="your_access_key"
)

# Dynamic Planning
client = PlanfulClient(
    base_url="https://demo.planful.com",
    access_token="your_access_token"
)
```

---

### Structured Planning API

#### Data Loads

- **List Data Load Rules**
  
  Retrieve all accessible Data Load Rules (DLRs):
  ```python
  dlrs = client.structured.data_loads.list_data_load_rules()
  for dlr in dlrs:
      print(dlr['DataLoadRuleId'], dlr['Name'], dlr['LoadItem'])
  ```

- **Get Running Data Load Status**
  
  Check the status of a running DLR:
  ```python
  status = client.structured.data_loads.get_running_dataload_status("DLR Name")
  print(status)
  ```

#### Transfer Data

- **Transfer File**

  Upload one or more CSV or ZIP files to Planful via a Data Load Rule:
  ```python
  response = client.structured.transfer_data.transfer_file(
      data_load_rule_name="FL GL Data",
      column_delimiter=",",
      files=[
          ("file", "data/GLData_3columns.csv"),
          ("file2", "data/GLData_Data_File2.csv"),
      ],
  )
  ```

  Notes:
  - CSV files are supported by default.
  - For large files, encode the CSV contents to base64 before zipping. ZIP files are accepted.
  - Multiple files (CSV, ZIP, or a mix) can be uploaded in the same request.
  - Optional parameters: ``row_delimiter``, ``callback_options`` (webhook for async loads).

- **Transfer at Once**

  Transfer data inline (up to 40 MB) without uploading a file:
  ```python
  response = client.structured.transfer_data.transfer_at_once(
      data_load_rule_name="FL GL Data",
      column_delimiter=",",
      payload="2022,01,100",
  )
  ```

  Notes:
  - The ``payload`` is a delimited string of the data to transfer.
  - Optional parameters: ``row_delimiter``, ``text_qualifier``.

---

#### Reports

- **Run Report**
  
  Execute a structured report and retrieve data:
  ```python
  report_data = client.structured.reports.run_report(
      report_code="Monthly Report",
      lineage="File Cabinet\\Reports"
  )
  ```
  
  With Excel-based lineage lookup and filters:
  ```python
  filters = [{"DimensionName": "Entity", "MemberIds": [116]}]
  report_data = client.structured.reports.run_report(
      report_code="Ops Report",
      lookup_file="C:/path/to/reports.xlsx",
      page_filters=filters,
      apply_page_filters=True
  )
  ```

---

#### GL Data

- **Extract GL Data**
  
  Retrieve GL data for a scenario with optional segment filters and OData parameters:
  ```python
  gl_rows = client.structured.gl_data.extract_gl_data(
      scenario="Actual",
      fiscal_year=2022,
      segment_filters={"Segment1": "111020", "Segment2": "Entityx","FiscalMonth": 2},
      apply_credit_debit=True,
      odata_params={"$top": "100"}
  )
  ```
  
  Notes:
  - Provide ``fiscal_year`` when ``scenario`` is Actual.
  - Segment filters must reference leaf-level members for Segment1-Segment8.
  - ``apply_credit_debit=True`` flips the sign for credit amounts to match Export Data extracts.
  - FiscalMonth should be entered in as integer
  - Use ``odata_params`` to pass `$filter`, `$select`, or other OData v4 options supported by the API.

---

#### Hierarchies & Segments

- **Extract Segment Data**

  Retrieve dimension/segment member data for any of the 8 segments. The API endpoint is
  `GET /financemodel/segments/Seg{n}/extract` and supports OData v4 filtering, sorting,
  and paging.

  ```python
  # Extract all Segment 1 (Account) members
  seg1 = client.structured.hierarchies.extract_segment(1)

  # Extract Segment 2 (Entity) members with a filter
  seg2 = client.structured.hierarchies.extract_segment(
      2,
      filters={"CurrencyCode": "USD"}
  )

  # Extract Segment 3 members with OData options
  seg3 = client.structured.hierarchies.extract_segment(
      3,
      odata_params={"$top": 50, "$orderby": "Code"}
  )
  ```

  Retrieve an alternate hierarchy instead of the Main hierarchy:
  ```python
  alt = client.structured.hierarchies.extract_segment(
      1,
      hierarchy_name="Alternate Hierarchy Name"
  )
  ```

  Return the response as CSV (Lineage column replaces Attributes/RollupLevels):
  ```python
  csv_data = client.structured.hierarchies.extract_segment(1, as_csv=True)
  ```

  **Response fields by segment:**

  | Field | Seg 1 | Seg 2 | Seg 3–8 |
  |---|:---:|:---:|:---:|
  | MemberId, Code, Name | ✓ | ✓ | ✓ |
  | RollupOperator, MemberType | ✓ | ✓ | ✓ |
  | ActiveStatus, Sort | ✓ | ✓ | ✓ |
  | ParentMemberId | ✓ | | |
  | ParentId | | ✓ | ✓ |
  | ParentCode | ✓ | ✓ | ✓ |
  | AccountType, AccountGroup | ✓ | | |
  | NormalDataInput, CreditDebit | ✓ | | |
  | Variance, TrialBalanceAccount | ✓ | | |
  | ReportCategoryName | ✓ | | |
  | CurrencyTypeCode, CurrencyTypeName | ✓ | | |
  | CurrencyCode, CurrencyName | | ✓ | |
  | ParentMemberCode, ParentMemberName, ParentMemberLabel | ✓ | | |
  | Attributes, RollupLevels | ✓ | ✓ | ✓ |

---

### Dynamic Planning API

#### Analytical Model

- **Run Calculation**
  
  Run a calculation script on a model:
  ```python
  result = client.dynamic.analytical_model.run_calculation(
      model_name="DP_SampleModel",
      calc_script_name="DP_SampleModel",
      variables={"MyVar": "SomeValue"}
  )
  ```

- **Get Calculation Status**
  
  Poll the current status of a calculation script using the same payload you used to kick it off:
  ```python
  status = client.dynamic.analytical_model.get_calculation_status(
      model_name="DP_SampleModel",
      calc_script_name="DP_SampleModel",
      variables={"MyVar": "SomeValue"}
  )
  ```

- **Export Model Data**
  
  Export data from a model with filters:
  ```python
  filters = [
      {"dimension": "Scenario", "filterType": "FixedMember", "filterValues": ["Actual"]},
      {"dimension": "Time", "filterType": "FixedMember", "filterValues": ["Dec-25"]}
  ]
  data = client.dynamic.analytical_model.export_model_data(
      model_name="Headcount",
      filters=filters,
      member_display="DisplayLabel",
      suppress_zeroes=True,
      operation_type="AND"
  )
  ```

- **Export Model Hierarchy**
  
  Export a model's dimension/attribute hierarchy:
  ```python
  hierarchy = client.dynamic.analytical_model.export_model_hierarchy(
      model_name="DP_SampleModel",
      dimension_name="Account"
  )
  ```

- **Clear Model Data**
  
  Clear some or all of a model's data, optionally scoping the clear with filters and email notifications:
  ```python
  clear_result = client.dynamic.analytical_model.clear_model_data(
      model_name="DPSample_ModelTest",
      filters=[
          {
              "dimension": "Account",
              "filterType": "MemberAndBelow",
              "filterValues": ["Expenses"],
          }
      ],
      success_notification=["ops@example.com"],
      failure_notification=["alerts@example.com"],
  )
  ```

#### External Source Model (ESM)

- **Export ESM Data**
  
  Export leaf-level data from an ESM:
  ```python
  result = client.dynamic.esm.export_esm_data(
      model_name="DP_ESM",
      delimiter=",",
      filters=[{"field": "Formula", "filterValues": ["0"]}],
      fields=["Month", "Status", "Emp_ID"]
  )
  ```

---

## Error Handling

All API methods raise descriptive exceptions on errors:
- `PlanfulAPIError`: General API errors
- `AuthenticationError`: Invalid credentials
- `NotFoundError`: Resource not found
- `RateLimitError`: Rate limit exceeded
- `ServerError`: Server-side errors

Example:
```python
try:
    ...
except PlanfulAPIError as e:
    print(f"API error: {e}")
```

---

## Utilities

- **Report Lineage Lookup**: Use the `ReportLookup` utility to map report codes to lineages from Excel files.

---

## Contributing

Contributions are welcome! Please open issues or submit pull requests for improvements.

## License

[MIT License](LICENSE)
