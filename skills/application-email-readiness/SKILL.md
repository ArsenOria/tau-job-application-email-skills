---
name: application-email-readiness
description: Review whether an existing job application email is ready for manual sending using supplied employer instructions, attachment approvals, and a human review of claims for the current draft revision.
---

# Application email readiness

1. Locate the user's local JSON inventory. If it is unavailable, ask for a file in the [documented format](references/application-email.md).
2. Run `python3 -B "<absolute path to this skill>/scripts/review_email.py" "<input JSON file>"` with the actual installed skill path. Use one direct Python Bash invocation. Read the bundled reference if needed and let the script read the data.
3. Return the full Markdown checklist. Preserve each open check and the distinction between recorded approval and the confirmation the user makes in their draft and files before sending. Relay a validation error as reported.

Keep the submission in the user's hands. Assess the exact application ID and draft revision from the input. Take the human's recorded approval as data.
