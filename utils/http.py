# planful_sdk/utils/http.py

import base64

import requests

from ..exceptions import (
    PlanfulAPIError,
    AuthenticationError,
    NotFoundError,
    RateLimitError,
    ServerError,
)


class HttpClient:
    """
    Low-level HTTP client used internally by PlanfulClient.
    """

    def __init__(
        self,
        base_url: str,
        access_id: str = None,
        access_key: str = None,
        access_token: str = None,
        timeout: int = 30,
    ):
        self.base_url = base_url.rstrip("/") #rstrip removes trailing slash
        self.timeout = timeout

        self.session = requests.Session()
        
        # Set default headers
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        
        # Determine authentication method and set appropriate header
        if access_token:
            # Dynamic Planning API uses X-Access-Token header
            headers["X-Access-Token"] = access_token
        elif access_id and access_key:
            # Structured Planning API uses Authorization header with Basic auth
            headers["Authorization"] = self._build_basic_auth(access_id, access_key)
        else:
            raise ValueError(
                "Either access_token or both access_id and access_key must be provided"
            )
        
        # Once all params are validated and headers are set, update the actual session headers. 
        # All requests made with this session will include these headers by default.
        self.session.headers.update(headers)

    # ---------------------------
    # Authentication helper
    # ---------------------------
    def _build_basic_auth(self, access_id: str, access_key: str) -> str:
        """
        Function is used in constructing the auth element of the header above
        for basic authentication. It encodes the access_id and access_key in the format 
        required by the API.
        """
        credentials = f"{access_id}:{access_key}".encode("utf-8")
        b64_creds = base64.b64encode(credentials).decode("utf-8")
        return f"Basic {b64_creds}"

    # ---------------------------
    # Core request method
    # ---------------------------
    def request(self, method: str, path: str, headers=None, **kwargs):
        url = f"{self.base_url}/{path.lstrip('/')}"
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)

        # For multipart file uploads, set Content-Type to None so
        # requests suppresses it and sets the correct multipart
        # boundary automatically.
        if "files" in kwargs:
            request_headers["Content-Type"] = None
        response = self.session.request(
            method=method, #HTTP method (GET, POST, etc.)
            url=url,
            timeout=self.timeout,
            headers=request_headers,
            **kwargs,
        )

        if response.ok:
            if response.status_code == 204: #meaning no content, so return None instead of trying to parse body
                return None
            content_type = response.headers.get("Content-Type", "").lower()
            if not content_type or "application/json" in content_type:
                try:
                    return response.json()
                except ValueError:
                    pass
            # For XML, CSV, or other non-JSON, return raw text
            # Return the response body as a decoded string if encoding is set, otherwise as raw bytes.
            # 'response' is the object returned by requests.Session.request(), representing the HTTP response.
            return response.text if response.encoding else response.content

        self._handle_error(response)

    # ---------------------------
    # Error handling
    # ---------------------------
    def _handle_error(self, response):
        try:
            payload = response.json()
            # Check if payload is a dict (some APIs return strings as JSON)
            if isinstance(payload, dict):
                message = payload.get("message", "Unknown error")
                details = payload.get("details")
            else:
                # If payload is not a dict (e.g., it's a string), use it directly
                message = str(payload)
                details = None
        except (ValueError, Exception):
            message = response.text
            details = None

        status = response.status_code

        if status in (401, 403):
            raise AuthenticationError(status, message, details)
        elif status == 404:
            raise NotFoundError(status, message, details)
        elif status == 429:
            raise RateLimitError(status, message, details)
        elif 500 <= status < 600:
            raise ServerError(status, message, details)
        else:
            raise PlanfulAPIError(status, message, details)

    # ---------------------------
    # Convenience methods
    # ---------------------------
    def get(self, path: str, params=None):
        return self.request("GET", path, params=params)

    def post(self, path: str, json=None):
        return self.request("POST", path, json=json)

    def put(self, path: str, json=None):
        return self.request("PUT", path, json=json)

    def delete(self, path: str):
        return self.request("DELETE", path)
