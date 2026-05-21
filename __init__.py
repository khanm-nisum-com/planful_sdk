"""Planful SDK - Python client for Planful API.

This SDK provides access to Planful's Structured Planning and Dynamic Planning APIs.

Authentication:
    The SDK supports two authentication methods depending on which API you're using:

    1. Basic Authentication (for Structured Planning API):
        - Use access_id and access_key credentials
        - Example:
            client = PlanfulClient(
                base_url="https://your-instance.planful.com",
                access_id="your_access_id",
                access_key="your_access_key"
            )
            reports = client.structured.reports.run_report(...)

    2. Bearer Token (for Dynamic Planning API):
        - Use access_token credential
        - Example:
            client = PlanfulClient(
                base_url="https://your-instance.planful.com",
                access_token="your_access_token"
            )
            export = client.dynamic.data_export.export_model_data(...)

Using Both APIs:
    If you need to use both Structured and Dynamic Planning APIs, create separate
    client instances with their respective authentication credentials:

        structured_client = PlanfulClient(
            base_url="https://your-instance.planful.com",
            access_id="your_access_id",
            access_key="your_access_key"
        )
        dynamic_client = PlanfulClient(
            base_url="https://your-instance.planful.com",
            access_token="your_access_token"
        )

API Namespaces:
    - structured: Access to Structured Planning APIs (reports, data loads, transfer data, etc.)
    - dynamic: Access to Dynamic Planning APIs (model data exports, etc.)
"""

from .client import PlanfulClient
from .exceptions import PlanfulAPIError

__all__ = [
    "PlanfulClient",
    "PlanfulAPIError",
]
