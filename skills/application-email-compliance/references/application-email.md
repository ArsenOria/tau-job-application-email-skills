# Application email inventory

Supply one UTF-8 JSON object with `instructions`, `draft` and `review`. Use only the documented keys and make the application, source, draft and material IDs non-sensitive aliases of 1–48 ASCII letters, digits, hyphens or underscores, starting with a letter or digit. Keep real records in your private workspace.

## Instructions

Copy requirements from the employer's instructions for the specific role. `application_id` identifies that application and `source` refers to your copy of the posting or instruction record. The key `recipient` contains one bare ASCII dot-atom mailbox with a DNS-style domain or `null` when the address has been left unrecorded. Record the draft’s single To mailbox here and check any Cc and Bcc manually. The comparison preserves the local part and ignores case in the domain. This parser accepts a single address in that subset of SMTP. [RFC 5321 §2.4](https://www.rfc-editor.org/rfc/rfc5321.html#section-2.4)

- `subject: {"mode":"exact","value":"Application OPS-24"}` compares the whole subject, including case and spaces.
- `subject: {"mode":"token","value":"OPS-24"}` looks for a case-sensitive marker. Adjacent Unicode word characters and hyphens make the match part of a larger identifier. `(OPS-24)` and `OPS-24/review` match. `OPS-240`, `OPS-24-A`, `préOPS-24` and `_OPS-24` fail the boundary check.
- `subject: {"mode":"any"}` explicitly allows any known nonempty subject for this workflow. Use `subject: null` when the subject instruction is unrecorded.
- `attachments` is either `null` for unrecorded rules, or an array of objects with `id` and `rule`, where `rule` is `required`, `optional` or `forbidden`. Required and optional rules can also specify a case-sensitive expected `filename`. A forbidden rule covers the full material ID. Use `[]` for a known empty material set.

Confirm which materials are permitted before sending. An unlisted material merits review. Employer instructions govern the recipient, subject, materials and formats. [San José State Career Center](https://careercenter.sjsu.edu/resources/resume-cover-letter-guide/) · [USF Career Services](https://myusf.usfca.edu/career-services/career-resources/resumes-cover-letters/emailing-applications)

## Draft and review

`draft` contains `draft_id`, `recipient`, `subject` and `attachments`. Choose a new `draft_id` whenever the recipient, subject, body, file or manifest changes. For `recipient` or `subject`, use `null` for unrecorded and `""` for a confirmed empty field. For `attachments`, use `null` for an unrecorded manifest, `[]` for no attachments or records with `id` and `filename`. Use a plain filename such as `Resume.pdf`; the tool reads the JSON inventory and compares strings. Check the actual files and their contents yourself.

`review` is `null` until you record a review, or an object with `application_id`, `draft_id`, `claims_approved` and `approved_attachments`. Use `claims_approved: true` if you verified the authored claims, `false` if you withheld approval and `null` if that check is unrecorded. Record each approved material as `{ "id": "resume", "filename": "Resume.pdf" }` for the exact revision. For manual-send readiness, the scope must match, every compliance check must pass, the human must have approved the claims and each approved material must match the current manifest by both ID and filename. An absent optional material needs no approval. The report stays local and ends at manual review.
