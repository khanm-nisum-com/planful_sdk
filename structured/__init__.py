from .data_loads import StructuredDataLoadsAPI
from .gl_data import StructuredGLDataAPI
from .hiearchies import StructuredHierarchy
from .reports import StructuredReportsAPI
from .transfer_data import TransferDataAPIs

class StructuredPlanningAPI:
    def __init__(self, client):
        self.data_loads = StructuredDataLoadsAPI(client)
        self.gl_data = StructuredGLDataAPI(client)
        self.hierarchies = StructuredHierarchy(client)
        self.reports = StructuredReportsAPI(client)
        self.transfer_data = TransferDataAPIs(client)
