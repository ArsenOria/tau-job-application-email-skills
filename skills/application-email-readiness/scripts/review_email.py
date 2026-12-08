"""Prepare a manual-send checklist from recorded draft reviews and approvals."""

from email_check import Check, command, compliance, context, table


def scope_check(application):
    review = application.review
    if review is None:
        return Check("Review scope", "Unrecorded", "Record a review for this application and draft revision.")
    if (review.application_id, review.draft_id) != (application.instructions.application_id, application.draft.draft_id):
        return Check("Review scope", "Mismatch", "Review the current application and draft revision.")
    return Check("Review scope", "Match", "The review applies to this application and draft revision.", True)


def claim_check(approved):
    if approved is True:
        return Check("Claims in the email body", "Approved", "The supplied review confirms the authored claims.", True)
    if approved is False:
        return Check("Claims in the email body", "Not approved", "Resolve the flagged claims before sending.")
    return Check("Claims in the email body", "Unrecorded", "Verify the authored claims and record your approval.")


def material_checks(approved, manifest):
    if manifest is None:
        return []
    records = {item.id: item for item in approved}
    checks = []
    for material in manifest:
        item = f"Approval for `{material.id}`"
        recorded = records.pop(material.id, None)
        if recorded is None:
            checks.append(Check(item, "Unrecorded", "Review and approve this material for the current draft."))
        elif recorded.filename != material.filename:
            checks.append(Check(item, "Filename mismatch", "Review the current file and update its approval."))
        else:
            checks.append(Check(item, "Approved", "The review covers the recorded material and filename.", True))
    checks.extend(Check(f"Approval for `{item.id}`", "Stale approval", "Remove the approval for a material absent from this draft.")
                  for item in records.values())
    return checks


def render(application):
    checks = compliance(application)
    scope = scope_check(application)
    checks.append(scope)
    if scope.accepted:
        review = application.review
        checks.append(claim_check(review.claims_approved))
        checks.extend(material_checks(review.approved_attachments, application.draft.attachments))
    blockers = [check for check in checks if not check.accepted]
    result = f"**Hold for review · {len(blockers)} open {'check' if len(blockers) == 1 else 'checks'}.**" if blockers else "**Ready for manual send based on the recorded checks.**"
    lines = ["# Job application email readiness", "", *context(application), result, "", *table(checks, "Manual review"), "",
             "Final step: Compare the recorded revision with the draft and files you intend to send."]
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
