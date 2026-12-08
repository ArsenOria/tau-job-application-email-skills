"""Validate local application-email metadata and compare it with supplied rules."""

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple


IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}")
MAILBOX = re.compile(
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
)


@dataclass(frozen=True)
class SubjectRule:
    mode: str
    value: Optional[str]


@dataclass(frozen=True)
class MaterialRule:
    id: str
    rule: str
    filename: Optional[str]


@dataclass(frozen=True)
class Material:
    id: str
    filename: str


@dataclass(frozen=True)
class Instructions:
    application_id: str
    source: str
    recipient: Optional[str]
    subject: Optional[SubjectRule]
    attachments: Optional[Tuple[MaterialRule, ...]]


@dataclass(frozen=True)
class Draft:
    draft_id: str
    recipient: Optional[str]
    subject: Optional[str]
    attachments: Optional[Tuple[Material, ...]]


@dataclass(frozen=True)
class Review:
    application_id: str
    draft_id: str
    claims_approved: Optional[bool]
    approved_attachments: Tuple[Material, ...]


@dataclass(frozen=True)
class ApplicationEmail:
    instructions: Instructions
    draft: Draft
    review: Optional[Review]


@dataclass(frozen=True)
class Check:
    item: str
    status: str
    detail: str
    accepted: bool = False


def object_fields(value, label, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    if set(required) - value.keys() or value.keys() - set(required) - set(optional):
        raise ValueError(f"{label} must have the documented fields")
    return value


def identifier(value, label):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ValueError(f"{label} must be an identifier of 1–48 ASCII letters, digits, hyphens or underscores")
    return value


def single_line(value, label):
    if not isinstance(value, str) or not value.isprintable() or not value.strip():
        raise ValueError(f"{label} must be nonempty, printable, single-line text")
    return value


def mailbox(value, label, *, permit_missing=False):
    if value is None or permit_missing and value == "":
        return value
    if not isinstance(value, str) or len(value) > 254 or not MAILBOX.fullmatch(value):
        raise ValueError(f"{label} must be one bare ASCII mailbox address")
    local, domain = value.split("@")
    if len(local) > 64:
        raise ValueError(f"{label} local part exceeds 64 characters")
    return f"{local}@{domain.lower()}"


def filename(value, label):
    value = single_line(value, label)
    if value != value.strip() or value in (".", "..") or any(char in value for char in "/\\:"):
        raise ValueError(f"{label} must be a plain filename without a path")
    return value


def rows(value, label, reader):
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array")
    items = []
    seen = set()
    for number, item in enumerate(value, start=1):
        entry = reader(item, f"{label} row {number}")
        if entry.id in seen:
            raise ValueError(f"{label} row {number} repeats a material ID")
        seen.add(entry.id)
        items.append(entry)
    return tuple(items)


def read_subject(value):
    if value is None:
        return None
    entry = object_fields(value, "instructions subject", ("mode",), ("value",))
    mode = entry["mode"]
    if mode == "any" and "value" not in entry:
        return SubjectRule(mode, None)
    if mode not in ("exact", "token") or "value" not in entry:
        raise ValueError("instructions subject needs exact/token with a value, or any without one")
    phrase = single_line(entry["value"], "instructions subject value")
    if mode == "token" and phrase != phrase.strip():
        raise ValueError("instructions subject token must have no surrounding whitespace")
    return SubjectRule(mode, phrase)


def read_material_rule(value, label):
    entry = object_fields(value, label, ("id", "rule"), ("filename",))
    key = identifier(entry["id"], f"{label} id")
    rule = entry["rule"]
    if rule not in ("required", "optional", "forbidden"):
        raise ValueError(f"{label} rule must be required, optional or forbidden")
    name = None
    if "filename" in entry:
        if rule == "forbidden":
            raise ValueError(f"{label} forbidden rules apply to the entire material ID")
        name = filename(entry["filename"], f"{label} filename")
    return MaterialRule(key, rule, name)


def read_material(value, label):
    entry = object_fields(value, label, ("id", "filename"))
    return Material(identifier(entry["id"], f"{label} id"), filename(entry["filename"], f"{label} filename"))


def read_instructions(value):
    entry = object_fields(value, "instructions", ("application_id", "source", "recipient", "subject", "attachments"))
    attachments = entry["attachments"]
    return Instructions(
        identifier(entry["application_id"], "instructions application_id"),
        identifier(entry["source"], "instructions source"),
        mailbox(entry["recipient"], "instructions recipient"),
        read_subject(entry["subject"]),
        None if attachments is None else rows(attachments, "instructions attachments", read_material_rule),
    )


def read_draft(value):
    entry = object_fields(value, "draft", ("draft_id", "recipient", "subject", "attachments"))
    subject, attachments = entry["subject"], entry["attachments"]
    if subject is not None and subject != "":
        subject = single_line(subject, "draft subject")
    return Draft(
        identifier(entry["draft_id"], "draft draft_id"),
        mailbox(entry["recipient"], "draft recipient", permit_missing=True),
        subject,
        None if attachments is None else rows(attachments, "draft attachments", read_material),
    )


def read_review(value):
    if value is None:
        return None
    entry = object_fields(value, "review", ("application_id", "draft_id", "claims_approved", "approved_attachments"))
    approval = entry["claims_approved"]
    if approval is not None and type(approval) is not bool:
        raise ValueError("review claims_approved must be true, false or null")
    return Review(
        identifier(entry["application_id"], "review application_id"),
        identifier(entry["draft_id"], "review draft_id"),
        approval,
        rows(entry["approved_attachments"], "review approved_attachments", read_material),
    )


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("input contains a duplicate JSON key")
        result[key] = value
    return result


def invalid_number(_):
    raise ValueError("input contains a nonfinite JSON number")


def load(path):
    try:
        data = Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ValueError("input must be a readable UTF-8 file") from None
    try:
        data = json.loads(data, object_pairs_hook=unique_fields, parse_constant=invalid_number)
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid JSON at line {error.lineno}, column {error.colno}") from None
    except RecursionError:
        raise ValueError("input JSON is nested too deeply") from None
    base = object_fields(data, "input", ("instructions", "draft", "review"))
    return ApplicationEmail(read_instructions(base["instructions"]), read_draft(base["draft"]), read_review(base["review"]))


def check_recipient(expected, actual):
    if expected is None:
        return Check("Recipient", "Unrecorded instructions", "Confirm the address in the employer's instructions.")
    if actual is None:
        return Check("Recipient", "Unrecorded draft", "Record the recipient from the current draft.")
    if not actual:
        return Check("Recipient", "Missing", "Add the requested recipient to the draft.")
    if expected != actual:
        return Check("Recipient", "Mismatch", "Check the draft recipient against the supplied instructions.")
    return Check("Recipient", "Match", "The recorded recipient matches the instructions.", True)


def check_subject(rule, actual):
    if rule is None:
        return Check("Subject", "Unrecorded instructions", "Confirm what the posting says about the subject.")
    if actual is None:
        return Check("Subject", "Unrecorded draft", "Record the subject from the current draft.")
    if not actual:
        return Check("Subject", "Missing", "Add a subject using the supplied instructions.")
    matches = (
        rule.mode == "any"
        or rule.mode == "exact" and actual == rule.value
        or rule.mode == "token" and re.search(rf"(?<![\w-]){re.escape(rule.value)}(?![\w-])", actual)
    )
    if not matches:
        return Check("Subject", "Mismatch", "Update the subject to match the supplied rule.")
    return Check("Subject", "Match", "The recorded subject satisfies the supplied rule.", True)


def check_material_rule(rule, material):
    item = f"Material `{rule.id}`"
    if material is None:
        if rule.rule == "required":
            return Check(item, "Missing required", "Add the required material to your draft.")
        return Check(item, "Absent", f"The {rule.rule} material is absent.", True)
    if rule.rule == "forbidden":
        return Check(item, "Forbidden", "Remove the material prohibited by the instructions.")
    if rule.filename is not None and rule.filename != material.filename:
        return Check(item, "Filename mismatch", "Check the exact filename in the instructions.")
    return Check(item, "Match", "The manifest meets the supplied material rule.", True)


def check_attachments(rules, manifest):
    if rules is None:
        return [Check("Attachment rules", "Unrecorded instructions", "Confirm what the posting says about attachments.")]
    if manifest is None:
        return [Check("Attachment manifest", "Unrecorded draft", "Record the current attachments, or an empty list.")]
    materials = {item.id: item for item in manifest}
    checks = [check_material_rule(rule, materials.pop(rule.id, None)) for rule in rules]
    checks.extend(
        Check(f"Material `{item.id}`", "Unexpected", "Confirm that this material is permitted before keeping it.")
        for item in materials.values()
    )
    return checks or [Check("Attachments", "Match", "No materials are expected or listed.", True)]


def compliance(application):
    rules, draft = application.instructions, application.draft
    return [check_recipient(rules.recipient, draft.recipient), check_subject(rules.subject, draft.subject),
            *check_attachments(rules.attachments, draft.attachments)]


def context(application):
    rules, draft = application.instructions, application.draft
    return [f"Application `{rules.application_id}` · Draft `{draft.draft_id}` · Instructions `{rules.source}`", ""]


def table(checks, detail_heading):
    return [
        f"| Item | Status | {detail_heading} |",
        "| --- | --- | --- |",
        *(f"| {check.item} | {check.status} | {check.detail} |" for check in checks),
    ]


def command(description, render):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", help="Path to the supplied application-email JSON")
    args = parser.parse_args()
    try:
        application = load(args.input)
    except ValueError as error:
        parser.exit(2, f"Error: {error}\n")
    print(render(application))
