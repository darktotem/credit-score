try:
    from server.models import db
    from server.models.audit_log import AuditLog
except ModuleNotFoundError:
    from models import db
    from models.audit_log import AuditLog


def log(actor, action, entity_type, entity_id=None, metadata=None):
    entry = AuditLog(
        actor_id=getattr(actor, "id", None) if actor is not None else None,
        action=action,
        entity_type=entity_type,
        entity_id=None if entity_id is None else str(entity_id),
        metadata_json=metadata,
    )
    db.session.add(entry)
    db.session.commit()
    return entry
