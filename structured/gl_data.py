from typing import Any, Dict, List, Optional, Sequence, Union


class StructuredGLDataAPI:
    """Access GL Data Extract endpoints for Structured Planning."""

    def __init__(self, client) -> None:
        self._client = client

    def extract_gl_data(
        self,
        scenario: str,
        fiscal_year: Optional[int] = None,
        filters: Optional[Dict[str, Union[str, Sequence[str]]]] = None,
        apply_credit_debit: Optional[bool] = None,
        odata_params: Optional[Dict[str, str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve GL data for a scenario with optional filters.

        Args:
            scenario: Scenario name (e.g., "Actual", "Budget"). Required.
            fiscal_year: Fiscal year for the extract. Mandatory when the
                scenario equals "Actual" (case-insensitive).
            filters: Optional mapping for Segment1-Segment8 filters
                (and related numeric fields like FiscalMonth). Provide only leaf-level
                members for each segment. Values can be a single member or an
                iterable of members. Multiple members for the same key are
                combined with ``or`` inside the generated OData ``$filter``
                clause; different keys are chained with ``and``. Numeric or
                boolean values are emitted without quotes so pass integers for
                columns such as FiscalMonth. Example::

                    {
                        "Segment1": ["95200", "95000"],
                        "Segment2": "NorthAmerica",
                        "FiscalMonth": 12
                    }
            apply_credit_debit: When True, flips the sign for credit amounts so
                that debits/credits align with Export Data extracts.
            odata_params: Optional mapping of OData v4 query options (e.g.,
                {"$filter": "FiscalMonth eq 1", "$top": "100"}). Keys
                without a leading ``$`` will be prefixed automatically.

        Returns:
            List[Dict[str, Any]]: GL data rows returned by the API.

        Raises:
            ValueError: If scenario is missing or Actual scenario lacks
                ``fiscal_year``.
        """
        if not scenario:
            raise ValueError("scenario is required")

        params: Dict[str, Any] = {"Scenario": scenario}

        if scenario.strip().lower() == "actual" and fiscal_year is None:
            raise ValueError("fiscal_year is required when scenario is 'Actual'")

        if fiscal_year is not None:
            params["FiscalYear"] = fiscal_year

        if apply_credit_debit is not None:
            params["ApplyCreditDebit"] = str(apply_credit_debit).lower()

        segment_filter_expr: Optional[str] = None  # Built OData clause from filters
        if filters:
            filter_blocks: List[str] = []
            for segment, members in filters.items():
                if members is None:
                    continue
                if isinstance(members, (str, bytes)):
                    member_list = [members]
                elif isinstance(members, (int, float, bool)):
                    member_list = [members]
                else:
                    member_list = [m for m in members if m is not None]
                if not member_list:
                    continue
                comparisons = []
                for member in member_list:
                    if isinstance(member, bool):
                        comparisons.append(f"{segment} eq {str(member).lower()}")
                        continue
                    if isinstance(member, (int, float)):
                        comparisons.append(f"{segment} eq {member}")
                        continue
                    value = str(member).replace("'", "''")
                    comparisons.append(f"{segment} eq '{value}'")
                if len(comparisons) == 1:
                    filter_blocks.append(comparisons[0])
                else:
                    filter_blocks.append(f"({' or '.join(comparisons)})")
            if filter_blocks:
                segment_filter_expr = " and ".join(filter_blocks)

        normalized_odata: Dict[str, Any] = {}
        if odata_params:
            for key, value in odata_params.items():
                param_name = key if key.startswith("$") else f"${key}"
                normalized_odata[param_name] = value

        if segment_filter_expr:
            existing_filter = normalized_odata.get("$filter")
            if existing_filter:
                normalized_odata["$filter"] = f"({segment_filter_expr}) and ({existing_filter})"
            else:
                normalized_odata["$filter"] = segment_filter_expr

        if normalized_odata:
            params.update(normalized_odata)

        path = "/financemodel/data/extract/gldata"
        return self._client.http.request("GET", path, params=params)
