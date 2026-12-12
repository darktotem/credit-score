from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from server.models.audit_log import AuditLog
