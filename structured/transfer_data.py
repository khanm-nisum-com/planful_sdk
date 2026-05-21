from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import mimetypes
import os


class TransferDataAPIs:
    """Access Data Transfer endpoints for Structured Planning.

    This class provides methods to transfer data files to Planful using
    Data Load Rules (DLRs). It supports uploading one or more CSV or
    ZIP files in a single request.

    Supported file formats:
        - **CSV**: Comma Separated Values (default).
        - **ZIP**: For large files, encode the CSV contents to base64
          before zipping. Multiple files (CSV, ZIP, or a mix) can be
          uploaded in the same request.
    """

    def __init__(self, client) -> None:
        self._client = client

    def transfer_file(
        self,
        data_load_rule_name: str,
        column_delimiter: str,
        files: List[Tuple[str, str]],
        row_delimiter: Optional[str] = None,
        callback_options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Transfer one or more data files to Planful via a Data Load Rule.

        Sends a multipart POST request containing the file(s) to be loaded.
        CSV files are supported by default. ZIP files are also accepted but
        require the CSV contents to be base64-encoded before zipping.

        Multiple files (CSV, ZIP, or a combination) can be uploaded in the
        same request.

        Args:
            data_load_rule_name (str): The name of the Data Load Rule (DLR)
                to execute. Required.
            column_delimiter (str): The column separator character used in
                the file(s). For example ``","`` for comma-separated values.
                Required.
            files (List[Tuple[str, str]]): A list of ``(field_name, file_path)``
                tuples representing the files to upload.  Each tuple contains:

                - **field_name** (str): The form field name for the file
                  (e.g. ``"file"``, ``"file2"``).
                - **file_path** (str): The local path to the file to upload.

                Example::

                    [
                        ("file", "path/to/GLData_3columns.csv"),
                        ("file2", "path/to/GLData_Data_File2.csv"),
                    ]

            row_delimiter (str, optional): The row separator character used
                in the file(s). For example ``"\\n"`` for newline-separated
                rows. Defaults to None (API default).
            callback_options (Dict[str, Any], optional): A dictionary
                specifying a webhook callback to invoke after the data
                transfer completes. Applicable for asynchronous load
                processes. Expected keys:

                - **Method** (str): HTTP method — ``"POST"`` or ``"PUT"``.
                - **Url** (str): The webhook URL to call.

                Defaults to None.

        Returns:
            dict: API response containing transfer details. Typical fields:

                - **DataLoadRuleId** (int): The unique identifier of the DLR.
                - **ExcecutionId** (str): The execution ID for this transfer.
                - **RunAsynchronously** (bool): Whether the load ran async.
                - **Attempts** (int): Number of transfer attempts.
                - **TransferResponse** (dict): Contains ``Success`` (bool)
                  and ``Message`` (str) describing the outcome.

        Raises:
            PlanfulAPIError: If the API request fails or returns an error.
            AuthenticationError: If authentication credentials are invalid.
            FileNotFoundError: If any of the specified file paths do not exist.

        Example:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_id="your_access_id",
            ...     access_key="your_access_key",
            ... )
            >>> response = client.structured.transfer_data.transfer_file(
            ...     data_load_rule_name="FL GL Data",
            ...     column_delimiter=",",
            ...     files=[
            ...         ("file", "data/GLData_3columns.csv"),
            ...         ("file2", "data/GLData_Data_File2.csv"),
            ...     ],
            ... )
            >>> print(response["TransferResponse"]["Message"])
            Data Transferred Successfully.
        """
        params: Dict[str, Any] = {
            "DataLoadRuleName": data_load_rule_name,
            "ColumnDelimiter": column_delimiter,
        }

        if row_delimiter is not None:
            params["RowDelimiter"] = row_delimiter

        if callback_options is not None:
            params["CallbackOptions"] = callback_options

        # Build multipart file list for requests
        _MIME_OVERRIDES = {".csv": "text/csv", ".zip": "application/zip"}
        multipart_files = []
        for field_name, file_path in files:
            filename = os.path.basename(file_path)
            ext = os.path.splitext(filename)[1].lower()
            content_type = _MIME_OVERRIDES.get(
                ext, mimetypes.guess_type(filename)[0] or "application/octet-stream"
            )
            multipart_files.append(
                (field_name, (filename, open(file_path, "rb"), content_type))
            )

        try:
            return self._client.http.request(
                "POST",
                "/financemodel/data/transferfile",
                params=params,
                files=multipart_files,
            )
        finally:
            # Ensure all file handles are closed
            for _, (_, file_obj, _) in multipart_files:
                file_obj.close()

    def transfer_at_once(
        self,
        data_load_rule_name: str,
        column_delimiter: str,
        payload: str,
        row_delimiter: Optional[str] = None,
        text_qualifier: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Transfer data to Planful in a single call without uploading a file.

        Sends the raw data as a string in the request body along with the
        Data Load Rule configuration. This is useful for smaller datasets
        that can be sent inline rather than as a file upload.

        Note:
            The maximum total request size is **40 MB**.

        Args:
            data_load_rule_name (str): The name of the Data Load Rule (DLR)
                to execute. Required.
            column_delimiter (str): The column separator character used in
                the payload data. For example ``","`` for comma-separated
                values. Required.
            payload (str): The raw data to transfer as a delimited string.
                For example ``"2022,01,100"`` for a single row with three
                columns. Multiple rows should be separated by the row
                delimiter. Required.
            row_delimiter (str, optional): The row separator character.
                Defaults to None (API default).
            text_qualifier (str, optional): The text qualifier character
                used to wrap field values that contain the delimiter.
                Defaults to None.

        Returns:
            dict: API response containing transfer details. Typical fields:

                - **DataLoadRuleId** (int): The unique identifier of the DLR.
                - **ExcecutionId** (str): The execution ID for this transfer.
                - **ChunksReceived** (int): Number of data chunks received.
                - **RecordsReceived** (int): Number of records received.
                - **RunAsynchronously** (bool): Whether the load ran async.
                - **Attempts** (int): Number of transfer attempts.
                - **TransferResponse** (dict): Contains ``Success`` (bool)
                  and ``Message`` (str) describing the outcome.

        Raises:
            PlanfulAPIError: If the API request fails or returns an error.
            AuthenticationError: If authentication credentials are invalid.

        Example:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_id="your_access_id",
            ...     access_key="your_access_key",
            ... )
            >>> response = client.structured.transfer_data.transfer_at_once(
            ...     data_load_rule_name="FL GL Data",
            ...     column_delimiter=",",
            ...     payload="2022,01,100",
            ... )
            >>> print(response["TransferResponse"]["Message"])
            Data Transferred Successfully.
        """
        body = {
            "DataLoadRuleConfig": {
                "DataLoadRuleName": data_load_rule_name,
                "ColumnDelimiter": column_delimiter,
                "RowDelimiter": row_delimiter,
                "TextQualifier": text_qualifier,
            },
            "Payload": payload,
        }

        return self._client.http.request(
            "POST", "/financemodel/data/transfer", json=body,
        )
