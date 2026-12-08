# Verification

Run these commands from the repository root with Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

The unit tests cover exact example output, domain and local-part casing, subject marker boundaries, known versus unrecorded inputs, material rules, revision and filename approval, and clean errors. The validator runs the four exact cases under the two skill evaluation folders. The trigger files hold positive and negative skill selection prompts.

- Application Email Compliance: [prompt](application-email-compliance/prompt.md), [expected Markdown](application-email-compliance/expected.md), [Claude run](application-email-compliance/runs.md)
- Application Email Readiness: [prompt](application-email-readiness/prompt.md), [expected Markdown](application-email-readiness/expected.md), [Claude run](application-email-readiness/runs.md)

Each Claude run used a separate working directory and a copy of the synthetic inventory. Claude activated the namespaced skill and executed its shipped Python CLI. [Saved outputs](../examples/README.md)
