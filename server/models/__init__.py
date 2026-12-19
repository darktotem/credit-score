from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

try:
    from server.models.audit_log import AuditLog
    from server.models.consumer import Consumer
    from server.models.loan import Loan, LoanStatusUpdate
    from server.models.data_request import DataRequest, DataRequestItem
    from server.models.collateral import Collateral 
       
except ModuleNotFoundError:
    from models.audit_log import AuditLog
    from models.consumer import Consumer
    from models.loan import Loan, LoanStatusUpdate
    from models.data_request import DataRequest, DataRequestItem
    from models.collateral import Collateral
