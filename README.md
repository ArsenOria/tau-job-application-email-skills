<p align="center">
  <a href="https://get-tau.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Tau" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Tau - Job Application Email Template Review Claude Skills</h1>

<p align="center">Review supplied metadata from a job application email template or existing draft with open-source Claude skills from <a href="https://get-tau.com">Tau</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-tau-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://get-tau.com"><img alt="Tau" src="https://img.shields.io/badge/Tau-6d5dfb"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="The local skills check a fictional application email and flag two open checks. A separate illustration shows hosted Tau submitting approved LinkedIn Easy Apply applications."></p>

| Capability | Without <a href="https://get-tau.com">Tau</a> | With <a href="https://get-tau.com">Tau</a> |
| --- | :---: | :---: |
| Check a supplied draft’s recipient, subject and attachment list against the posting | ✅ | ✅ |
| Check recorded claim and material approvals for the current draft | ✅ | ✅ |
| Find matching LinkedIn Easy Apply jobs using your resume | ❌ | ✅ |
| Submit approved Easy Apply applications from your LinkedIn account | ❌ | ✅ |
| Auto-submit eligible LinkedIn Easy Apply applications (Pro and Max) | ❌ | ✅ |

Review an existing application email locally before sending it yourself. Hosted Tau finds matching jobs and applies through LinkedIn Easy Apply. [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation) [Connect Tau](https://get-tau.com/pricing)

**Without the skill.** Open the employer’s instructions alongside your draft. Compare the recipient, exact subject words or role code, and list of requested materials. Review your claims and the actual files before sending.

**Subscription.** Starter ($49/month) supports up to 5 applications a day and 100 a month. Pro ($99/month) supports up to 10 a day and 300 a month. Max ($199/month) supports up to 15 a day. You approve each application by default and can enable Autopilot on Pro and Max. The card-required 5-day free trial supports up to 5 a day on every plan. Prices exclude tax.

**Connected source.** The two skills read a local JSON inventory and print Markdown. The hosted Tau service applies separately through LinkedIn Easy Apply.

## Overview

When you prepare a job application email from a template, use the employer’s instructions for the specific role. Record the recipient, subject rule and attachment requirements, then compare them with your current draft. [San José State Career Center](https://careercenter.sjsu.edu/resources/resume-cover-letter-guide/) · [USF Career Services](https://myusf.usfca.edu/career-services/career-resources/resumes-cover-letters/emailing-applications)

- [Application Email Compliance](skills/application-email-compliance/SKILL.md) checks the supplied header and material list.
- [Application Email Readiness](skills/application-email-readiness/SKILL.md) adds a review of claims and exact material approvals scoped to the current draft.

## Quick start

### Check the fictional Operations Associate application

Run from the repository root with Python 3.9 or newer.

```sh
python3 -B skills/application-email-compliance/scripts/check_email.py examples/application-email.json
python3 -B skills/application-email-readiness/scripts/review_email.py examples/application-email.json
```

The [compliance report](examples/compliance.md) passes five of six checks. The [readiness checklist](examples/readiness.md) keeps the missing work sample and unrecorded claim review open.

### Run the installed audit

Copy the [synthetic inventory](examples/application-email.json) into a working folder and open Claude Code there.

> Use the application-email-compliance skill with application-email.json. Run the bundled script and return its full Markdown.

> Use the application-email-readiness skill with application-email.json. Run the bundled script and return its full Markdown.

Compare with the [examples and recorded Claude Code responses](examples/README.md).

## Install

### Install from an extracted copy

Download or clone this repository. Add the repository root as a local marketplace, then install the plugin. See the [example inputs and installed runs](examples/README.md).

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install tau-job-application-email@tau-job-application-email
```

### Install from GitHub

Run these at the Claude Code prompt. The marketplace adds both skills under one plugin.

```text
/plugin marketplace add ArsenOria/tau-job-application-email-skills
/plugin install tau-job-application-email@tau-job-application-email
```

**Portable skill package.** For a client supporting individual skill uploads, zip one skill folder with this repository's LICENSE and NOTICE. Keep its SKILL.md, scripts and references together.

<details>
<summary>Update the skills</summary>

Pull the latest commit (or re-download), then refresh the marketplace and rerun the quick start to confirm the output still matches the examples.

```sh
claude plugin marketplace update tau-job-application-email
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Application Email Compliance](skills/application-email-compliance/SKILL.md) | Does this draft match the posting’s recipient, subject and attachment instructions? | A Markdown report of satisfied, missing, mismatched and unrecorded metadata. |
| [Application Email Readiness](skills/application-email-readiness/SKILL.md) | Which checks remain open before I send this draft? | A manual-send checklist with draft-scoped claim and material approvals. |

## What to export

| Task | Report or file |
| --- | --- |
| Record the application and draft | [Employer instructions, draft metadata and any recorded approvals](examples/application-email.json) |
| Check the instruction match | [Recipient, subject and attachment checks](examples/compliance.md) |
| Review before sending | [Draft scope, claim review and current material approvals](examples/readiness.md) |

Use the [local JSON inventory](skills/application-email-compliance/references/application-email.md) with non-sensitive aliases and plain filenames.

## On your own or with <a href="https://get-tau.com">Tau</a>

**Local files.** Run compliance first, then resolve open review checks. Check the actual draft and attachments in your email client before sending.

**Tau connector.** Tau finds matching LinkedIn Easy Apply jobs, fills supported forms from your resume and previous answers, and waits for information it needs from you. You approve each application by default. You can enable Autopilot on Pro and Max. [Tau Easy Apply automation](https://get-tau.com/linkedin-easy-apply-automation)

### Connect <a href="https://get-tau.com">Tau</a>

1. Choose a [Tau plan](https://get-tau.com/pricing) and connect your LinkedIn account in Tau.
2. Provide your reviewed resume and answer questions Tau sends you.
3. Approve matching Easy Apply jobs or enable Autopilot on an eligible plan.

See the [connection guide](connector/README.md).

## Trust

Keep real applications, filenames and approvals in your private workspace. Use synthetic records in public reports. LinkedIn prohibits unauthorized software that automates site activity. Tau discloses a risk of LinkedIn account restrictions from its hosted automation. [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a1341543) · [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation)

See the [security policy](.github/SECURITY.md).

## Limits

The local format uses one To mailbox and a supplied attachment manifest. Verify any Cc and Bcc, actual file contents, and claims in your email client. Readiness relies on the approvals and draft revision you record. The local workflow ends with manual review.

## FAQ

<details>
<summary>Can I use a job application email template with these skills?</summary>

Use the template to prepare your own draft. Record the posting’s requirements and the draft’s recipient, subject and attachment metadata, then run the checks.

</details>

<details>
<summary>How does the subject check handle a job reference number?</summary>

Choose exact to compare the whole subject or token to match the supplied marker at word and hyphen boundaries. Both comparisons preserve case.

</details>

<details>
<summary>Do I need to attach optional items to pass the check?</summary>

An absent optional item passes. If you include it, confirm it matches the instructions and approve its exact ID and filename for this revision.

</details>

<details>
<summary>What approval should I record for the draft?</summary>

Use the current application and draft revision IDs. Verify your authored claims and approve the current materials using their exact IDs and filenames.

</details>

<details>
<summary>How does Tau fit into the application process?</summary>

Tau applies through LinkedIn Easy Apply with approval by default and optional Autopilot on Pro and Max. The local email skills help you review a draft for manual sending. [Tau Easy Apply documentation](https://get-tau.com/linkedin-easy-apply-automation)

</details>

## Sponsor <a href="https://get-tau.com">Tau</a>

Tau maintains these MIT-licensed skills. You can support the project by starring it or sharing a synthetic example of a review issue.

## Contributing

Include synthetic instructions and draft metadata, the command you ran, and expected and actual output. Read the [verification guide](tests/README.md).

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://get-tau.com">Tau</a> repositories

- [Tau Cover Letter Skills](https://github.com/ArsenOria/tau-cover-letter-skills) — Prepare or review a cover letter with approved facts and job evidence.
- [Tau Direct Apply Skills](https://github.com/ArsenOria/tau-direct-apply-skills) — Build public ATS search links and verify employer careers pages.
- [Tau Application History Skills](https://github.com/ArsenOria/tau-application-history-skills) — Reconcile job search snapshots and report observed outcomes over time.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://get-tau.com">Tau</a></p>
