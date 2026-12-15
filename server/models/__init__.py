from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

try:
    from server.models.audit_log import AuditLog
    from server.models.consumer import Consumer
except ModuleNotFoundError:
    from models.audit_log import AuditLog
    from models.consumer import Consumer
