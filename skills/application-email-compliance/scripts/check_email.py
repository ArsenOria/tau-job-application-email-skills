"""Check a draft's local email metadata against recorded employer instructions."""

from email_check import command, compliance, context, table


def render(application):
    checks = compliance(application)
    matched = sum(check.accepted for check in checks)
    lines = ["# Job application email compliance", "", *context(application),
             f"**{matched} of {len(checks)} checks satisfied**", "", *table(checks, "Finding"), "",
             "Scope: This report compares supplied header and attachment metadata."]
    return "\n".join(lines)


if __name__ == "__main__":
    command(__doc__, render)
