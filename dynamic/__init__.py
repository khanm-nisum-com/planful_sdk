from .analytical_model import AnalyticalModelAPI
from .analytical_model import EsmApi

class DynamicPlanningAPI:
    def __init__(self, client):
        self.analytical_model = AnalyticalModelAPI(client)
        self.esm = EsmApi(client)