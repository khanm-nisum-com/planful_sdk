class StructuredDataLoadsAPI:
    def __init__(self, client):
        self._client = client

    def list_data_load_rules(self):
        """
        Retrieves a list of all Data Load Rules (DLRs) accessible to the user.

        This method fetches all available Data Load Rules that the user has access to.
        Each DLR in the response includes its identifier, name, and type.

        Args:
            None

        Returns:
            dict: A dictionary containing the list of Data Load Rules. The response includes:
                - DataLoadRuleId (int): The unique identifier of the DLR.
                - Name (str): The name of the DLR.
                - LoadItem (str): The type/category of the DLR.

        Raises:
            PlanfulAPIError: If the API request fails or returns an error status.
            AuthenticationError: If authentication credentials are invalid or missing.
            ServerError: If the server encounters an error while processing the request.

        Example:
            >>> client = PlanfulClient(base_url="...", access_id="...", access_key="...")
            >>> dlrs = client.structured.data_loads.list_data_load_rules()
            >>> for dlr in dlrs:
            ...     print(f"ID: {dlr['DataLoadRuleId']}, Name: {dlr['Name']}, Type: {dlr['LoadItem']}")
        """
        return self._client.http.request(
            "GET", "/financemodel/data/rules"
        )
    
    def get_running_dataload_status(self, data_load_rule_name: str):
        """ Retrieves the execution status of a currently running Data Load Rule (DLR)
        in Structured Planning.

        This API checks whether there is an active execution for the specified
        Data Load Rule. The request requires only the DLR name as a query parameter.

        If there is no active execution for the specified DLR, the API returns
        a 404 Not Found response.

        If an execution is in progress, detailed execution metadata is returned,
        such as job identifiers, start time, status, and progress information.


        Args:

            load_rule_name (str):
                The name of the Data Load Rule (DLR) to check.

        Returns:
            Dict[str, Any]:
                A dictionary containing execution details if a DLR is currently running.
                Typical response fields may include:
                    - jobId
                    - loadRuleName
                    - status
                    - startTime
                    - initiatedBy
                    - progressPercentage
                    - recordsProcessed
                    - recordsRejected
                    - errorMessage (if applicable)

        Raises:
            NotFoundError:
                If there is no active execution for the specified DLR.

            AuthenticationError:
                If authentication fails.

            PlanfulAPIError:
                For other API-related errors."""
        
        return self._client.http.request(
            "GET", "/financemodel/data/GetRuningDataLoadStatus", params={"dlrName": data_load_rule_name}
        )
    

