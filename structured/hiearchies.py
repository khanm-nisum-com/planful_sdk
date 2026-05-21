from typing import Any, Dict, List, Optional, Sequence, Union


# Response fields for Segment 1 (accounts – has the most properties)
SEG1_FIELDS = [
    "MemberId", "Code", "Name", "RollupOperator", "MemberType",
    "ActiveStatus", "Sort", "ParentMemberId", "AccountType",
    "AccountGroup", "NormalDataInput", "CreditDebit", "Variance",
    "TrialBalanceAccount", "ReportCategoryName", "CurrencyTypeCode",
    "CurrencyTypeName", "ParentCode", "ParentMemberCode",
    "ParentMemberName", "ParentMemberLabel", "Attributes", "RollupLevels",
]

# Response fields for Segment 2 (entities – includes currency info)
SEG2_FIELDS = [
    "MemberId", "Code", "Name", "RollupOperator", "MemberType",
    "ActiveStatus", "Sort", "ParentId", "CurrencyCode", "CurrencyName",
    "ParentCode", "Attributes", "RollupLevels",
]

# Response fields for Segments 3–8 (custom dimensions – common schema)
SEG3_TO_8_FIELDS = [
    "MemberId", "Code", "Name", "RollupOperator", "MemberType",
    "ActiveStatus", "Sort", "ParentId", "ParentCode",
    "Attributes", "RollupLevels",
]


class StructuredHierarchy:
    def __init__(self, client) -> None:
        self._client = client

    # ------------------------------------------------------------------
    # OData filter builder (shared with GL data pattern)
    # ------------------------------------------------------------------
    @staticmethod
    def _build_odata_filter(
        filters: Optional[Dict[str, Union[Sequence[Any], Any]]],
    ) -> Optional[str]:
        """Build an OData ``$filter`` clause from a *filters* mapping.

        Values can be a single scalar or an iterable of scalars.  Multiple
        values for the same key are combined with ``or``; different keys
        are joined with ``and``.  Numeric / boolean values are emitted
        without quotes.
        """
        if not filters:
            return None
        filter_blocks: List[str] = []
        for field, members in filters.items():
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
            comparisons: List[str] = []
            for member in member_list:
                if isinstance(member, bool):
                    comparisons.append(f"{field} eq {str(member).lower()}")
                elif isinstance(member, (int, float)):
                    comparisons.append(f"{field} eq {member}")
                else:
                    value = str(member).replace("'", "''")
                    comparisons.append(f"{field} eq '{value}'")
            if len(comparisons) == 1:
                filter_blocks.append(comparisons[0])
            else:
                filter_blocks.append(f"({' or '.join(comparisons)})")
        return " and ".join(filter_blocks) if filter_blocks else None

    @staticmethod
    def _normalize_odata(
        odata_params: Optional[Dict[str, Any]],
        extra_filter: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Normalise OData params (auto-prefix ``$``) and merge filters."""
        normalized: Dict[str, Any] = {}
        if odata_params:
            for key, value in odata_params.items():
                param_name = key if key.startswith("$") else f"${key}"
                normalized[param_name] = value
        if extra_filter:
            existing = normalized.get("$filter")
            if existing:
                normalized["$filter"] = f"({extra_filter}) and ({existing})"
            else:
                normalized["$filter"] = extra_filter
        return normalized

    # ------------------------------------------------------------------
    # Segment extract
    # ------------------------------------------------------------------
    def extract_segment(
        self,
        segment_number: int,
        hierarchy_name: Optional[str] = None,
        filters: Optional[Dict[str, Union[Sequence[Any], Any]]] = None,
        odata_params: Optional[Dict[str, Any]] = None,
        as_csv: bool = False,
    ) -> Union[List[Dict[str, Any]], str]:
        """
        Retrieve segment / dimension member data.

        Calls ``GET /financemodel/segments/Seg{n}/extract`` for the
        requested segment.  Supports OData v4 query options for sorting,
        filtering, and paging.

        Args:
            segment_number: Segment to extract (1 to 8).
            hierarchy_name: Optional hierarchy name.  When omitted the Main
                hierarchy is returned; pass an alternate hierarchy name to
                retrieve that hierarchy instead.
            filters: Optional mapping of response-field names to values
                used to build an OData ``$filter`` clause.  Values can be
                scalars or iterables.  Example::

                    {"AccountType": "Revenue", "ActiveStatus": True}

                **Segment 1** fields: MemberId, Code, Name,
                RollupOperator, MemberType, ActiveStatus, Sort,
                ParentMemberId, AccountType, AccountGroup, NormalDataInput,
                CreditDebit, Variance, TrialBalanceAccount,
                ReportCategoryName, CurrencyTypeCode, CurrencyTypeName,
                ParentCode, ParentMemberCode, ParentMemberName,
                ParentMemberLabel.

                **Segment 2** fields: MemberId, Code, Name,
                RollupOperator, MemberType, ActiveStatus, Sort,
                ParentId, CurrencyCode, CurrencyName, ParentCode.

                **Segments 3 to 8** fields: MemberId, Code, Name,
                RollupOperator, MemberType, ActiveStatus, Sort,
                ParentId, ParentCode.
            odata_params: Additional OData v4 query options passed through
                verbatim (e.g. ``{"$top": 100, "$orderby": "Code"}``).
                Keys without a leading ``$`` are prefixed automatically.
            as_csv: When ``True`` the response is returned as a CSV string
                instead of parsed JSON.  Note: CSV responses do not include
                Attributes or RollupLevels arrays; a Lineage column is
                provided instead.

        Returns:
            Parsed JSON (list of dicts) by default, or a CSV string when
            *as_csv* is ``True``.

        Raises:
            ValueError: If *segment_number* is not between 1 and 8.
        """
        if not 1 <= segment_number <= 8:
            raise ValueError("segment_number must be between 1 and 8")

        params: Dict[str, Any] = {}
        if hierarchy_name is not None:
            params["HierarchyName"] = hierarchy_name

        filter_expr = self._build_odata_filter(filters)
        odata = self._normalize_odata(odata_params, filter_expr)
        if odata:
            params.update(odata)

        headers = None
        if as_csv:
            headers = {"Accept": "text/csv"}

        path = f"/financemodel/segments/Seg{segment_number}/extract"
        return self._client.http.request("GET", path, params=params, headers=headers)

   