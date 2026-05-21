class StructuredReportsAPI:
    def __init__(self, client):
        self._client = client

    def run_report(
        self,
        report_code: str,
        lineage: str = None,
        cube_name: str = "RepCube",
        page_filters: list = None,
        apply_page_filters: bool = False,
        lookup_file: str = None,
    ):
        """
        Executes a structured report and retrieves the report data.

        This method sends a request to the report data provider to generate and retrieve
        data from a specified structured report with optional filtering.

        The lineage can be provided directly or looked up from an Excel file containing
        report metadata. If lookup_file is provided, the lineage will be automatically
        retrieved based on the report_code.

        Args:
            report_code (str): The code of the report to execute. This is a required identifier
                for the report.
            lineage (str, optional): The path/location of the report in the folder hierarchy.
                - For reports in the File Cabinet: use "File Cabinet"
                - For reports in folders: use "\\" to separate folder codes
                  (e.g., "File Cabinet\\Dynamic Reports")
                If not provided and lookup_file is specified, lineage will be looked up
                from the Excel file. Defaults to None.
            cube_name (str): The cube type for the report. Valid values are:
                - "RepCube": For standard/regular reports (default)
                - "Workforce": For Workforce-specific reports
                Defaults to "RepCube".
            page_filters (list, optional): List of filter objects to apply to the report.
                Each filter object should contain:
                - "DimensionName" (str): The dimension name (e.g., "Entity", "Scenario")
                - "MemberIds" (list): List of integer member IDs (e.g., [116, 117])
                Example: [{"DimensionName": "Entity", "MemberIds": [116]}]
                Defaults to None.
            apply_page_filters (bool, optional): Whether to apply the page_filters.
                Set to True to apply filters, False to ignore them.
                Defaults to False.
            lookup_file (str, optional): Path to an Excel file containing report metadata.
                If provided, lineage will be automatically looked up based on report_code
                if lineage is not explicitly provided.
                Defaults to None.

        Returns:
            dict: The report data response from the API, containing the generated report output.

        Raises:
            PlanfulAPIError: If the API request fails or returns an error status.
            AuthenticationError: If authentication credentials are invalid.
            NotFoundError: If the report is not found.
            ValueError: If lineage is not provided and cannot be looked up.

        Example:
            Using lineage directly:
                >>> client = PlanfulClient(base_url="...", access_id="...", access_key="...")
                >>> report_data = client.structured.reports.run_report(
                ...     report_code="Monthly Report",
                ...     lineage="File Cabinet\\Reports"
                ... )
            
            Using Excel file lookup with filters:
                >>> filters = [{"DimensionName": "Entity", "MemberIds": [116]},
                ...            {"DimensionName": "Scenario", "MemberIds": [1]}]
                >>> report_data = client.structured.reports.run_report(
                ...     report_code="Monthly Ops Report",
                ...     lookup_file="C:\\path\\to\\reports.xlsx",
                ...     page_filters=filters,
                ...     apply_page_filters=True
                ... )
        """
        # Determine the lineage
        if lineage is None:
            if lookup_file is None:
                raise ValueError("Either lineage must be provided or lookup_file must be specified")
            
            # Import here to avoid circular imports
            from ..utils.report_lookup import ReportLookup
            
            lookup = ReportLookup(lookup_file)
            lineage = lookup.get_lineage_by_report_code(report_code)
        
        payload = {
            "ReportCode": report_code,
            "Lineage": lineage,
            "CubeName": cube_name,
            "PageFilters": page_filters or [],
            "ApplyPageFilters": apply_page_filters,
        }
        
        # Only include PageFilters in payload if it's provided and not empty
        if page_filters is not None and len(page_filters) > 0:
            payload["PageFilters"] = page_filters
        
        print(payload)
        return self._client.http.request(
            "POST", "/WkReportDataProvider/GetReportData", json=payload
        )
