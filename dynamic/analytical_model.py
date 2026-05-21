# typing doesn't actually throw back an error if wrong type is passed. It is for doc purposes
from typing import Dict, Optional, Union, Any


class AnalyticalModelAPI:
    def __init__(self, client):
        self._client = client

    def run_calculation(
        self,
        model_name: str,
        calc_script_name: str,
        variables: Optional[dict] = None,
        timeout: Optional[Union[int, float]] = None,
    ) -> Dict[str, Any]:
        """
        Run a Calculation (Calc Script) on a Master or Analytic model.

        This method invokes a calculation script enabled to run in the background for the specified model.
        You can optionally pass variables and their values to the calculation.

        Args:
            model_name (str): Name of the model. (Required)
            calc_script_name (str): Name of the Calculation (Calc Script). (Required)
            variables (Optional[dict]): Optional dictionary of variable names and their values to pass to the calculation.
                Example: {"Variable1": "Value1", "Variable2": 123}
            timeout (Optional[Union[int, float]]): Per-request timeout in seconds.

        Returns:
            Dict[str, Any]: API response for the calculation run request.

        Raises:
            PlanfulAPIError: On non-2xx responses.
            AuthenticationError: If authentication token is invalid.

        Example:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_token="your_access_token"
            ... )
            >>> result = client.dynamic.analytical_model.run_calculation(
            ...     model_name="DP_SampleModel",
            ...     calc_script_name="DP_SampleModel",
            ...     variables={"MyVar": "SomeValue"}
            ... )
        
        nisum-specific calcs by model and calc script name, so no generic example available. 
        The above is just an example of how to call the method with variables.

        Model: Headcount
        Calc Script Name: 1. Download Data, Calculate, and Write-Back
        This script runs the headcount for the months designated in variables 

        Model: Headcount
        Calc Script Name: 2. Seniority Mapping and Writeback
        This script runs the seniority headcount for the months designated in variables

        """
        path = "/api/modeling/model/calcscript/run"
        payload = {
            "modelName": model_name,
            "calcScriptName": calc_script_name,
        }
        if variables:
            payload["runtimeValues"] = variables
        else:
            payload["runtimeValues"] = None

        return self._client.http.request("POST", path, json=payload)

    def get_calculation_status(
        self,
        model_name: str,
        calc_script_name: str,
        variables: Optional[dict] = None,
        timeout: Optional[Union[int, float]] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve the latest status for a Calculation (Calc Script) on a Master or Analytic model.

        This method polls the calculation status endpoint using the same payload structure as
        ``run_calculation`` so any runtime variables must also be provided here.

        Args:
            model_name (str): Name of the model. (Required)
            calc_script_name (str): Name of the Calculation (Calc Script). (Required)
            variables (Optional[dict]): Optional dictionary of runtime variables used for the calculation.
            timeout (Optional[Union[int, float]]): Per-request timeout in seconds.

        Returns:
            Dict[str, Any]: API response containing calculation status metadata.

        Raises:
            PlanfulAPIError: On non-2xx responses.
            AuthenticationError: If authentication token is invalid.

        Example:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_token="your_access_token"
            ... )
            >>> status = client.dynamic.analytical_model.get_calculation_status(
            ...     model_name="DP_SampleModel",
            ...     calc_script_name="DP_SampleModel",
            ...     variables={"MyVar": "SomeValue"}
            ... )
        """
        path = "/api/modeling/model/calcscript/status"
        payload = {
            "modelName": model_name,
            "calcScriptName": calc_script_name,
        }
        if variables:
            payload["runtimeValues"] = variables
        else:
            payload["runtimeValues"] = None

        return self._client.http.request("POST", path, json=payload)

    def export_model_data(
        self,
        model_name: str,
        filters: Optional[list] = None,
        member_display: Optional[str] = None,
        suppress_zeroes: Optional[bool] = True,
        operation_type: Optional[str] = "OR",
        timeout: Optional[Union[int, float]] = None,
    ) -> Dict[str, Any]:
            """
            Export data from a Dynamic Planning model using optional filters and export options.

            This method exports data from a specified model with optional dimension-based filtering
            and export configuration options.

            Args:
                model_name (str): Model name (e.g., "DP_AggSmallModel"). Required.
                filters (Optional[list]): Optional list of filter objects to restrict exported data.
                    Each filter object should have:
                    - dimension (str): Dimension name (e.g., "Scenario", "Department", "Time", "Account")
                    - filterType (str): Type of filter - "FixedMember" or "MemberAndBelow". If value is roll up member,
                        filterType must be "MemberAndBelow" to include all children of the rollup in the export.
                    - filterValues (list): List of member values to filter by (e.g., ["S1", "Q2"])
                    Example: [{"dimension": "Scenario", "filterType": "FixedMember", "filterValues": ["S1"]}]
                    Defaults to None.
                member_display (Optional[str]): Display format for member names.
                    Valid values: "Code" or "Display Label". Defaults to "Code" if not specified.
                suppress_zeroes (Optional[bool]): Whether to suppress zero values in the export.
                    Set to True to exclude zero values, False to include them. Defaults to True if not specified.
                operation_type (Optional[str]): Logical operation for combining multiple filter values.
                    Valid values: "OR" or "AND". Defaults to "OR" if not specified.
                    - "OR": Returns data matching any of the filter values
                    - "AND": Returns data matching all of the filter values
                timeout (Optional[Union[int,float]]): Per-request timeout in seconds.

            Returns:
                Dict[str, Any]: Export response data from the API.

            Raises:
                PlanfulAPIError: On non-2xx responses.
                AuthenticationError: If authentication token is invalid.

            Example:
                >>> client = PlanfulClient(
                ...     base_url="https://na04api.planful.com",
                ...     access_token="your_access_token"
                ... )
                >>> filters = [
                ...     {
                ...         "dimension": "Scenario",
                ...         "filterType": "FixedMember",
                ...         "filterValues": ["Actual"]
                ...     },
                ...     {
                ...         "dimension": "Time",
                ...         "filterType": "FixedMember",
                ...         "filterValues": ["Dec-25"]
                ...     }
                ... ]
                >>> data = client.dynamic.export.export_model_data(
                ...     model_name="Headcount",
                ...     filters=filters,
                ...     member_display="DisplayLabel",
                ...     suppress_zeroes=True,
                ...     operation_type="AND"
                ... )
            """
            path = "/api/modeling/model/data/export"
            payload = {"model": model_name}
            
            if filters:
                payload["filters"] = filters
            if member_display is not None:
                payload["memberDisplay"] = member_display
            if suppress_zeroes is not None:
                payload["suppressZeroes"] = suppress_zeroes
            if operation_type is not None:
                payload["operationType"] = operation_type
            
            return self._client.http.request("POST", path, json=payload)
    
    def export_model_hierarchy(
            self,
            model_name: str,
            dimension_name: str,
            include_attributes: Optional[bool] = True,
            include_dimension: Optional[bool] = False,
    ):
        """
        Export the entire dimension/attribute hierarchy from a specified model in JSON format.

        This API exports the hierarchy, including:
            - Hierarchy member code
            - Hierarchy member parent (not present for the root member)
            - Hierarchy member rollup operator
            - Hierarchy member display label
            - Mapped attributes (if include_attributes is True)
            - Mapped dimensions (if include_dimension is True)

        Note:
            - AP (Direct Access to PCR) models and the HACPM_Financial model are not supported.
            - The root member will not have a Member-Parent tag.

        Parameters:
            model_name (str): Name of the model. If the model does not exist, the operation is canceled. (Mandatory)
            dimension_name (str): Name of the Dimension/Attribute associated with this model. If it does not exist, the operation is canceled. (Mandatory)
            include_attributes (bool, optional): Include attribute mapping if applicable. Defaults to True.
            include_dimension (bool, optional): Include dimension mapping if applicable. Defaults to False.

        Returns:
            dict: JSON response containing the exported hierarchy structure.
        """
        path = "/api/modeling/model/dimension/export"
        payload = {
            "model": model_name,
            "dimension": dimension_name,
            "includeAttributes": include_attributes,
            "includeDimension": include_dimension
        }
        return self._client.http.request("POST", path, json=payload)
    
    def clear_model_data(
        self,
        model_name: str,
        filters: Optional[list] = None,
        success_notification: Optional[list] = None,
        failure_notification: Optional[list] = None,
        timeout: Optional[Union[int, float]] = None,
    ) -> Dict[str, Any]:
        """
        Clear data from a Master or Analytic model, optionally scoping the clear to specific members.

        Args:
            model_name (str): Model name whose data should be cleared. Required.
            filters (Optional[list]): Optional list of filter objects to scope the clear. Each filter
                should include ``dimension``, ``filterType`` (e.g., "FixedMember" or "MemberAndBelow"),
                and ``filterValues``.
            success_notification (Optional[list]): Optional list of email addresses that are notified on success.
            failure_notification (Optional[list]): Optional list of email addresses that are notified on failure.
            timeout (Optional[Union[int, float]]): Per-request timeout in seconds.

        Returns:
            Dict[str, Any]: API response acknowledging the clear request.

        Note:
            When ``filters`` is omitted, the entire model is cleared. Notifications are optional and can be
            configured independently for success and failure events.
        """
        path = "/api/modeling/model/data/clear"
        payload = {"modelName": model_name}

        if filters:
            payload["filters"] = filters
        if success_notification:
            payload["successNotification"] = success_notification
        if failure_notification:
            payload["failureNotification"] = failure_notification

        return self._client.http.request("POST", path, json=payload)


class EsmApi:
        def __init__(self, client):
            self._client = client

        def export_esm_data(
            self,
            model_name: str,
            delimiter: str = ",",
            filters: Optional[list] = None,
            fields: Optional[list] = None,
            data: Optional[list] = [],
            timeout: Optional[Union[int, float]] = None,
        ) -> Dict[str, Any]:
            """
            Export leaf-level data from an External Source Model (ESM) in XML format.

            This API allows you to export leaf-level data from a specified external source model. You can specify filters and fields to export specific data.

            Args:
                model_name (str): Name of the ESM model. (Required)
                delimiter (str): Delimiter to separate text strings. (Required)
                filters (Optional[list]): List of filter dicts, each with 'field' and 'filterValues'. Example: [{"field": "Formula", "filterValues": ["0"]}]
                fields (Optional[list]): List of field names to include in the export. If not provided, all columns are selected.
                data (Optional[list]): Reserved for future use. Pass an empty list or omit.
                timeout (Optional[Union[int, float]]): Per-request timeout in seconds.

            Returns:
                Dict[str, Any]: API response containing the exported data.

            Raises:
                PlanfulAPIError: On non-2xx responses.
                AuthenticationError: If authentication token is invalid.

            Example:
                >>> client = PlanfulClient(
                ...     base_url="https://demo.planful.com",
                ...     access_token="your_access_token"
                ... )
                >>> result = client.dynamic.esm.export_leaf_data(
                ...     model_name="DP_ESM",
                ...     delimiter=",",
                ...     filters=[{"field": "Formula", "filterValues": ["0"]}],
                ...     fields=["Month", "Status", "Emp_ID"]
                ... )
            """
            path = "/api/modeling/sourcemodel/data/export"
            payload = {
                "modelName": model_name,
                "delimiter": delimiter,
                "filters": filters if filters is not None else [],
                "fields": fields if fields is not None else [],
                "data": data if data is not None else [],
            }
            return self._client.http.request(
                "POST",
                path,
                json=payload,
                #headers={"Accept": "application/xml"},
            )
    

    