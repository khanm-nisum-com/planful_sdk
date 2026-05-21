# planful_sdk/client.py

from .utils import HttpClient
from .structured import StructuredPlanningAPI
from .dynamic import DynamicPlanningAPI
#from .platform import PlatformAPI


class PlanfulClient:
    """
    Main client for interacting with Planful APIs.

    This client provides access to both Structured Planning and Dynamic Planning APIs.
    Authentication method is determined by the credentials provided.

    Attributes:
        http: Internal HTTP client used for making requests.
        structured: API namespace for Structured Planning endpoints.
        dynamic: API namespace for Dynamic Planning endpoints.

    Args:
        base_url (str): Base URL of your Planful instance (e.g., https://demo.planful.com).
        access_id (str, optional): Access ID for Basic authentication (Structured Planning API).
            Required if access_token is not provided.
        access_key (str, optional): Access Key for Basic authentication (Structured Planning API).
            Required if access_token is not provided. Must be provided with access_id.
        access_token (str, optional): Bearer token for authentication (Dynamic Planning API).
            Required if access_id and access_key are not provided.
        timeout (int, optional): Request timeout in seconds. Defaults to 30.

    Raises:
        ValueError: If neither (access_id + access_key) nor access_token is provided.

    Examples:
        For Structured Planning API:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_id="your_access_id",
            ...     access_key="your_access_key"
            ... )
            >>> reports = client.structured.reports.run_report(...)
            

        For Dynamic Planning API:
            >>> client = PlanfulClient(
            ...     base_url="https://demo.planful.com",
            ...     access_token="your_access_token"
            ... )
            >>> export = client.dynamic.data_export.export_model_data(...)

        For using both APIs, create separate client instances with respective credentials:
            >>> structured_client= PlanfulClient(See above args)
            >>> dynamic_client = PlanfulClient(See above args)
    """
    def __init__(
        self,
        base_url: str,
        access_id: str = None,
        access_key: str = None,
        access_token: str = None,
        timeout: int = 30,
    ):
        # Create HTTP client with appropriate authentication
        self.http = HttpClient(
            base_url=base_url,
            access_id=access_id,
            access_key=access_key,
            access_token=access_token,
            timeout=timeout,
        )

        # API namespaces
        self.structured = StructuredPlanningAPI(self)
        self.dynamic = DynamicPlanningAPI(self)
        #self.platform = PlatformAPI(self)

    # Optional pass-throughs (nice DX)
    def request(self, method: str, path: str, **kwargs):
        return self.http.request(method, path, **kwargs)

    def get(self, *args, **kwargs):
        return self.http.get(*args, **kwargs)

    def post(self, *args, **kwargs):
        return self.http.post(*args, **kwargs)

    def put(self, *args, **kwargs):
        return self.http.put(*args, **kwargs)

    def delete(self, *args, **kwargs):
        return self.http.delete(*args, **kwargs)
