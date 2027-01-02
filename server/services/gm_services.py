
def approve_loan(
    organization_id,
    loan_id,
    manager_id,
    decision_note=None
):
    loan = Loan.query.filter_by(
        id=loan_id,
        organization_id=organization_id
    ).first()

    if loan is None:
        raise ValueError("Loan not found.")

    if loan.approval_status != ApprovalStatus.PENDING:
        raise ValueError("Loan has already been reviewed.")

    loan.approval_status = ApprovalStatus.APPROVED
    loan.approved_by = manager_id
    loan.approved_at = datetime.now(timezone.utc)
    loan.decision_note = (
        decision_note.strip() if decision_note else None
    )

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {
        "id": loan.id,
        "approval_status": loan.approval_status.value,
        "approved_by": loan.approved_by,
        "approved_at": loan.approved_at.isoformat(),
        "decision_note": loan.decision_note
    }


def reject_loan(
    organization_id,
    loan_id,
    manager_id,
    decision_note
):
    if not decision_note or not decision_note.strip():
        raise ValueError("A rejection reason is required.")

    loan = Loan.query.filter_by(
        id=loan_id,
        organization_id=organization_id
    ).first()

    if loan is None:
        raise ValueError("Loan not found.")

    if loan.approval_status != ApprovalStatus.PENDING:
        raise ValueError("Loan has already been reviewed.")

    loan.approval_status = ApprovalStatus.REJECTED
    loan.approved_by = manager_id
    loan.approved_at = datetime.now(timezone.utc)
    loan.decision_note = decision_note.strip()

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return {
        "id": loan.id,
        "approval_status": loan.approval_status.value,
        "reviewed_by": loan.approved_by,
        "reviewed_at": loan.approved_at.isoformat(),
        "decision_note": loan.decision_note
    }
