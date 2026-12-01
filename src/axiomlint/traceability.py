"""Requirement traceability and baseline change-control checks (WP-002).

Structural checks only. PASS means no detected structural error and no open
human decision; it is not approval, independent verification or standards
compliance. INCONCLUSIVE means no error was found but at least one requirement
waits for a recorded human decision. Nothing here makes a network call or
executes repository content.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from axiomlint.schema import InvalidRecord, check_json_value, check_schema, validate

PLAN = "docs/reference/axiomlint-plan.md"
REQUIREMENTS = "governance/requirements/requirements.json"
TRACE = "governance/requirements/traceability.json"
HISTORY = "governance/requirements/baseline-history.json"
AMBIGUITY = "governance/requirements/ambiguity-review.md"
INDEX = "governance/work-packages/index.json"
CONFIG = "config/project.json"
CLAUSES = "governance/requirements/clause-inventory.json"
CLAUSE_HISTORY = "governance/requirements/clause-inventory-history.json"
DECISIONS = "governance/registers/decisions.json"
DECISION_ID = re.compile(r"^DEC-[0-9]{3}$")
CLAUSE_ALGORITHM = "plan-clauses-v1"
SCHEMAS = {
    "requirement": "schemas/requirement.schema.json",
    "traceability": "schemas/traceability.schema.json",
    "history": "schemas/baseline-history.schema.json",
    "clauses": "schemas/clause-inventory.schema.json",
    "clause_history": "schemas/clause-inventory-history.schema.json",
}

# Wording that cannot be tested without a further human decision. Matching is
# case-insensitive on whole words, so "misleading" does not match "leading".
# FIND-WP002-S2-007 added the brief's words and the register examples S2 found
# (safe/unsafe, rigorous, complete, calibrated, small, compact, too large,
# strongest), and single words also match common inflections (-ly, -er, -est).
# A lexicon cannot be complete; the residual risk is recorded in the
# ambiguity review and left to independent review.
VAGUE_TERMS = (
    "appropriate", "adequate", "adequately", "sufficient", "sufficiently",
    "reasonable", "reasonably", "acceptable", "meaningful", "practical",
    "practically", "when practical", "where supported", "where available",
    "where applicable", "where possible", "where meaningful", "as needed",
    "leading", "robust", "user-friendly", "easy", "fast", "useful",
    "defensible", "actionable", "higher-risk", "cheapest", "state-of-the-art",
    "safe", "unsafe", "rigorous", "complete", "calibrated", "small", "compact",
    "too large", "strongest",
)
# Phrases that contain a listed word but have a fixed meaning recorded
# elsewhere; they are removed before matching. Each names its definition.
DEFINED_PHRASES = {
    "safe runner": "WP-006 package title; scope fixed by governance/work-packages/WP-006.md",
    "unsafe paths": "src/axiomlint/evidence/store.py: object names that are not lowercase SHA-256 digests, "
                    "or store paths that pass through a symlink (REQ-EVID-002 acceptance)",
}


def _inflections(term: str) -> set[str]:
    forms = {term}
    if " " in term or "-" in term:
        return forms
    if term.endswith("le"):
        forms.add(term[:-1] + "y")
    elif term.endswith("y"):
        forms |= {term[:-1] + "ily", term[:-1] + "ier", term[:-1] + "iest"}
    else:
        forms.add(term + "ly")
    if term.endswith("e"):
        forms |= {term + "r", term + "st"}
    elif not term.endswith("y"):
        forms |= {term + "er", term + "est"}
    return forms


_FORMS = {form: term for term in VAGUE_TERMS for form in _inflections(term)}
_VAGUE = re.compile(
    r"(?<![A-Za-z-])(" + "|".join(re.escape(t) for t in sorted(_FORMS, key=len, reverse=True))
    + r")(?![A-Za-z-])",
    re.IGNORECASE,
)
_DEFINED = re.compile("|".join(re.escape(p) for p in sorted(DEFINED_PHRASES, key=len, reverse=True)),
                      re.IGNORECASE)
PLACEHOLDER_OWNERS = {"", "TBD", "TBA", "PENDING", "TODO", "UNASSIGNED", "NONE", "N/A", "?"}
AMB_ID = re.compile(r"\bAMB-[0-9]{3}\b")

ReadFile = Callable[[str], "bytes | None"]
FileExists = Callable[[str], bool]


@dataclass(frozen=True)
class Result:
    errors: tuple[str, ...]
    open_decisions: tuple[str, ...]

    @property
    def verdict(self) -> str:
        if self.errors:
            return "FAIL"
        return "INCONCLUSIVE" if self.open_decisions else "PASS"


def parse_json(data: bytes) -> Any:
    """Parse JSON bytes, rejecting duplicate keys and non-finite constants."""
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                raise InvalidRecord(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def bad_constant(value: str) -> None:
        raise InvalidRecord(f"non-JSON constant {value}")

    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_constant)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise InvalidRecord(str(exc)) from exc
    check_json_value(value)
    return value


def row_digest(row: Any) -> str:
    """SHA-256 of a record's canonical JSON form (sorted keys, no spaces, UTF-8)."""
    text = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def vague_terms(text: str) -> list[str]:
    """Listed vague words (as matched, lower-case) outside defined phrases."""
    return sorted({m.group(1).lower() for m in _VAGUE.finditer(_DEFINED.sub(" ", text))})


_SENTENCE = re.compile(r"(?<=[.!?])(?:\[\^[0-9]+\])*\s+(?=[A-Z*`\[(])")


def plan_clauses(text: str) -> list[tuple[str, str]]:
    """Plan clauses (algorithm plan-clauses-v1) as (heading, text) pairs, in order.

    Outside fenced code: each list item and each table row (except separator
    rows) is one clause; every other non-blank, non-heading line is split into
    sentences after '.', '!' or '?' (and any footnote markers) when the next
    character starts a new sentence. A clause before the first heading has
    heading "".
    """
    clauses: list[tuple[str, str]] = []
    heading = ""
    fenced = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            fenced = not fenced
            continue
        if fenced or not stripped:
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            heading = match.group(2)
            continue
        if re.fullmatch(r"\|?\s*:?-{3,}.*", stripped):
            continue
        if re.match(r"^([-*]|\d+\.)\s", stripped) or stripped.startswith("|"):
            parts = [stripped]
        else:
            parts = [part.strip() for part in _SENTENCE.split(stripped) if part.strip()]
        clauses.extend((heading, part) for part in parts)
    return clauses


def plan_headings(text: str) -> list[str]:
    """Markdown ATX heading texts outside fenced code blocks, in order."""
    headings: list[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        match = None if fenced else re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            headings.append(match.group(2))
    return headings


def _duplicates(values: list[str]) -> list[str]:
    seen: set[str] = set()
    dup: set[str] = set()
    for value in values:
        (dup if value in seen else seen).add(value)
    return sorted(dup)


def check_model(read_file: ReadFile, file_exists: FileExists, pinned_plan_sha256: str) -> Result:
    """Run every traceability and change-control check over a file view."""
    errors: list[str] = []
    fail = errors.append

    def load(path: str, what: str) -> Any:
        data = read_file(path)
        if data is None:
            fail(f"malformed: {what} missing ({path})")
            return None
        try:
            return parse_json(data)
        except InvalidRecord as exc:
            fail(f"malformed: {what} {path}: {exc}")
            return None

    schemas: dict[str, Any] = {}
    for name, path in SCHEMAS.items():
        schema = load(path, f"{name} schema")
        if schema is not None:
            try:
                check_schema(schema)
                schemas[name] = schema
            except InvalidRecord as exc:
                fail(f"malformed: {name} schema: {exc}")
    if len(schemas) != len(SCHEMAS):
        return Result(tuple(errors), ())

    plan_bytes = read_file(PLAN)
    req_bytes = read_file(REQUIREMENTS)
    amb_bytes = read_file(AMBIGUITY)
    requirements = load(REQUIREMENTS, "requirements")
    packages = load(INDEX, "work-package index")
    trace = load(TRACE, "traceability")
    history = load(HISTORY, "baseline history")
    inventory = load(CLAUSES, "clause inventory")
    inv_bytes = read_file(CLAUSES)
    clause_history = load(CLAUSE_HISTORY, "clause inventory history")
    decisions = load(DECISIONS, "decision register")
    if plan_bytes is None:
        fail(f"malformed: plan missing ({PLAN})")
    if amb_bytes is None:
        fail(f"malformed: ambiguity review missing ({AMBIGUITY})")
    if None in (plan_bytes, req_bytes, amb_bytes, requirements, packages, trace, history, inventory,
                clause_history, decisions):
        return Result(tuple(errors), ())

    try:
        if not isinstance(requirements, list) or not isinstance(packages, list):
            raise InvalidRecord("requirements and index must be arrays")
        for row in requirements:
            validate(row, schemas["requirement"], f"$.requirements[{row.get('id', '?') if isinstance(row, dict) else '?'}]")
        validate(trace, schemas["traceability"], "$.traceability")
        validate(history, schemas["history"], "$.history")
        validate(inventory, schemas["clauses"], "$.clauses")
        validate(clause_history, schemas["clause_history"], "$.clause_history")
        if not isinstance(decisions, list) or not all(isinstance(d, dict) for d in decisions):
            raise InvalidRecord("decision register must be an array of records")
        for wp in packages:
            if not isinstance(wp, dict) or not isinstance(wp.get("id"), str) or not isinstance(wp.get("requirements"), list):
                raise InvalidRecord("work-package index rows need id and requirements")
        plan_text = plan_bytes.decode("utf-8")
        amb_text = amb_bytes.decode("utf-8")
    except (InvalidRecord, UnicodeError) as exc:
        fail(f"malformed: {exc}")
        return Result(tuple(errors), ())

    reqs = {row["id"]: row for row in requirements}
    wps = {wp["id"]: wp for wp in packages}

    # 1. Duplicates.
    for rid in _duplicates([row["id"] for row in requirements]):
        fail(f"duplicate: requirement ID {rid}")
    for aid in _duplicates([a["id"] for a in trace["ambiguities"]]):
        fail(f"duplicate: ambiguity ID {aid}")
    for heading in _duplicates([s["heading"] for s in trace["plan_sections"]]):
        fail(f"duplicate: plan section row {heading!r}")
    for pid in _duplicates([p["package"] for p in trace["packages"]]):
        fail(f"duplicate: package row {pid}")
    for path in _duplicates([e["path"] for e in trace["evidence"]]):
        fail(f"duplicate: evidence row {path}")
    for aid in sorted({a["id"] for a in trace["ambiguities"]} & set(reqs)):
        fail(f"duplicate: ambiguity ID reuses requirement ID {aid}")

    # 2. Orphans, owners, packages (forward links).
    headings = plan_headings(plan_text)
    heading_set = set(headings)
    for rid, row in reqs.items():
        if row["owner"].strip().upper() in PLACEHOLDER_OWNERS:
            fail(f"missing-owner: {rid} owner {row['owner']!r}")
        if row["package"] not in wps:
            fail(f"nonexistent-package: {rid} names {row['package']}")
        if row["obligation"] == "MANDATORY":
            if not row["source_sections"]:
                fail(f"orphan: mandatory {rid} has no plan source section")
            for field in ("verification", "acceptance", "statement", "rationale", "source"):
                if not row[field].strip():
                    fail(f"orphan: mandatory {rid} has empty {field}")
        for heading in row["source_sections"]:
            if heading not in heading_set:
                fail(f"plan-coverage: {rid} cites unknown plan section {heading!r}")
        if row["status"] == "IMPLEMENTED" and not row["evidence"]:
            fail(f"orphan: IMPLEMENTED {rid} has no evidence")
        if row["status"] == "VERIFIED" and not row["evidence"]:
            fail(f"orphan: VERIFIED {rid} has no evidence")

    # 3. Plan coverage and section reverse links.
    if hashlib.sha256(plan_bytes).hexdigest() != pinned_plan_sha256:
        fail("plan-coverage: plan bytes differ from the pinned plan digest")
    if trace["plan"]["sha256"] != pinned_plan_sha256 or trace["plan"]["path"] != PLAN:
        fail("plan-coverage: traceability plan identity differs from the pinned plan")
    rows_by_heading = {s["heading"]: s for s in trace["plan_sections"]}
    if [s["heading"] for s in trace["plan_sections"]] != headings:
        missing = [h for h in headings if h not in rows_by_heading]
        extra = [h for h in rows_by_heading if h not in heading_set]
        detail = f"missing {missing[:5]}, unknown {extra[:5]}" if (missing or extra) else "order differs"
        fail(f"plan-coverage: plan section rows do not match plan headings ({detail})")
    cited: dict[str, set[str]] = {}
    for rid, row in reqs.items():
        for heading in row["source_sections"]:
            cited.setdefault(heading, set()).add(rid)
    for heading, section in rows_by_heading.items():
        listed = set(section["requirements"])
        if section["disposition"] == "NORMATIVE":
            if not listed:
                fail(f"plan-coverage: normative section {heading!r} lists no requirement")
        elif listed or not section["reason"].strip():
            fail(f"plan-coverage: non-normative section {heading!r} must list no requirement and give a reason")
        for rid in sorted(listed - set(reqs)):
            fail(f"missing-reverse-link: section {heading!r} lists unknown {rid}")
        for rid in sorted((listed & set(reqs)) - cited.get(heading, set())):
            fail(f"missing-reverse-link: section {heading!r} lists {rid}, which does not cite it")
        for rid in sorted(cited.get(heading, set()) - listed):
            fail(f"missing-reverse-link: {rid} cites {heading!r}, which does not list it")

    # 4. Package reverse links.
    rows_by_package = {p["package"]: p for p in trace["packages"]}
    for pid in sorted(set(rows_by_package) - set(wps)):
        fail(f"nonexistent-package: traceability package row {pid}")
    for pid, wp in wps.items():
        prow = rows_by_package.get(pid)
        owned = {rid for rid, row in reqs.items() if row["package"] == pid}
        if prow is None:
            fail(f"missing-reverse-link: no traceability row for {pid}")
            continue
        if not owned:
            fail(f"orphan: {pid} owns no requirement")
        listed = set(prow["owned"])
        for rid in sorted(owned - listed):
            fail(f"missing-reverse-link: {pid} row omits owned {rid}")
        for rid in sorted(listed - owned):
            fail(f"missing-reverse-link: {pid} row lists {rid}, owned elsewhere or unknown")
        if prow["governing"] != wp["requirements"]:
            fail(f"missing-reverse-link: {pid} governing list differs from the work-package index")
        for rid in prow["governing"]:
            if rid not in reqs:
                fail(f"missing-reverse-link: {pid} governing requirement {rid} unknown")

    # 5. Evidence reverse index, orphan and deleted evidence.
    claimed: dict[str, set[str]] = {}
    for rid, row in reqs.items():
        for path in row["evidence"]:
            claimed.setdefault(path, set()).add(rid)
    indexed = {e["path"]: set(e["requirements"]) for e in trace["evidence"]}
    for path, rids in sorted(indexed.items()):
        if not rids or path not in claimed:
            fail(f"orphan-evidence: {path} is indexed but no requirement cites it")
        elif rids != claimed[path]:
            fail(f"missing-reverse-link: evidence {path} index {sorted(rids)} != citing {sorted(claimed[path])}")
    for path in sorted(set(claimed) - set(indexed)):
        fail(f"missing-reverse-link: evidence {path} cited by {sorted(claimed[path])} is not indexed")
    for path in sorted(set(claimed) | set(indexed)):
        if not _safe_relative(path):
            fail(f"deleted-evidence: invalid evidence path {path!r}")
        elif not file_exists(path):
            fail(f"deleted-evidence: {path} does not exist")

    # 6. Ambiguity and untestable wording.
    ambiguities = {a["id"]: a for a in trace["ambiguities"]}
    open_by_req: dict[str, list[str]] = {}
    for aid, amb in ambiguities.items():
        for rid in amb["requirements"]:
            if rid not in reqs:
                fail(f"ambiguity: {aid} names unknown requirement {rid}")
            if amb["status"] == "OPEN_HUMAN_DECISION":
                open_by_req.setdefault(rid, []).append(aid)
        if amb["status"] == "OPEN_HUMAN_DECISION" and (amb["resolution"] or amb["decision_ref"]):
            fail(f"ambiguity: open {aid} already carries a resolution")
        if amb["status"] == "RESOLVED":
            if not amb["resolution"].strip() or not amb["decision_ref"].strip():
                fail(f"ambiguity: resolved {aid} lacks resolution text or decision record")
            elif not file_exists(amb["decision_ref"]):
                fail(f"ambiguity: resolved {aid} decision record {amb['decision_ref']} does not exist")
    mentioned = set(AMB_ID.findall(amb_text))
    for aid in sorted(set(ambiguities) - mentioned):
        fail(f"ambiguity: {aid} is not described in {AMBIGUITY}")
    for aid in sorted(mentioned - set(ambiguities)):
        fail(f"ambiguity: {AMBIGUITY} mentions unknown {aid}")
    for rid, row in reqs.items():
        # Statement, acceptance and verification text are all scanned (FIND-WP002-S2-007).
        terms = sorted(set(vague_terms(row["statement"])) | set(vague_terms(row["acceptance"]))
                       | set(vague_terms(row["verification"])))
        pending = open_by_req.get(rid, [])
        if terms and not pending:
            fail(f"untestable: {rid} uses {terms} without an open ambiguity entry")
        if terms and row["human_decision"] != "REQUIRED":
            fail(f"untestable: {rid} uses {terms} but human_decision is not REQUIRED")
        if row["human_decision"] == "REQUIRED":
            if not pending:
                fail(f"ambiguity: {rid} requires a human decision but has no open ambiguity entry")
            if row["status"] != "DRAFT":
                fail(f"ambiguity: {rid} awaits a human decision but is {row['status']}, not DRAFT")
        elif pending:
            fail(f"ambiguity: {rid} has open {pending} but human_decision is not REQUIRED")

    # 7. Baseline change control.
    errors.extend(_check_history(history, requirements, req_bytes, read_file))

    # 8. Clause-level plan coverage (FIND-WP002-S2-001).
    baseline_digests = {b["sha256"] for b in clause_history["baselines"]}
    errors.extend(_check_clauses(inventory, plan_clauses(plan_text), rows_by_heading, reqs,
                                 pinned_plan_sha256, file_exists, decisions, baseline_digests, read_file))

    # 9. Clause inventory change control (FIND-WP002-S3D-001).
    errors.extend(_check_history(clause_history, inventory["clauses"], inv_bytes, read_file,
                                 path=CLAUSES, label="clause-change-control", rows_of=_inventory_rows))

    open_decisions = tuple(sorted(aid for aid, a in ambiguities.items() if a["status"] == "OPEN_HUMAN_DECISION"))
    return Result(tuple(errors), open_decisions)


def _check_clauses(inventory: dict[str, Any], extracted: list[tuple[str, str]],
                   sections: dict[str, dict[str, Any]], reqs: dict[str, dict[str, Any]],
                   pinned_plan_sha256: str, file_exists: FileExists, decisions: list[dict[str, Any]],
                   baseline_digests: set[str], read_file: ReadFile) -> list[str]:
    """Every plan clause is listed, in order, with a disposition; nothing is dropped.

    The inventory must equal the clauses extracted from the pinned plan exactly.
    A CARRIED clause names requirements that exist and cite its heading; a
    NON_NORMATIVE clause gives a reason (and is the only option in a
    non-normative section); a NOT_CARRIED clause needs a reason. A NOT_CARRIED
    clause, and a NON_NORMATIVE clause in a normative section, must also cite an
    APPROVED decision register row whose evidence names the clause ID and the
    digest of a recorded clause inventory baseline (FIND-WP002-S3D-001). Every
    mandatory requirement carries at least one clause.
    """
    errors: list[str] = []
    fail = errors.append
    if inventory["plan"] != {"path": PLAN, "sha256": pinned_plan_sha256}:
        fail("clause-coverage: clause inventory plan identity differs from the pinned plan")
    if inventory["algorithm"] != CLAUSE_ALGORITHM:
        fail(f"clause-coverage: clause inventory algorithm is not {CLAUSE_ALGORITHM}")
    rows = inventory["clauses"]
    listed = [(row["heading"], row["text"]) for row in rows]
    if listed != extracted:
        index = next((i for i, (a, b) in enumerate(zip(listed, extracted)) if a != b),
                     min(len(listed), len(extracted)))
        missing = [c for c in extracted if c not in listed]
        extra = [c for c in listed if c not in extracted]
        detail = (f"first difference at clause {index + 1}; {len(missing)} plan clause(s) not listed, "
                  f"{len(extra)} listed clause(s) not in the plan")
        if missing:
            detail += f"; e.g. missing {missing[0][0]!r}: {missing[0][1][:80]!r}"
        fail(f"clause-coverage: clause inventory does not match the plan clauses ({detail})")
    for cid in _duplicates([row["id"] for row in rows]):
        fail(f"clause-coverage: duplicate clause ID {cid}")
    carried: set[str] = set()
    for row in rows:
        cid, heading, kind = row["id"], row["heading"], row["disposition"]
        section = sections.get(heading)
        normative = section is not None and section["disposition"] == "NORMATIVE"
        if len(set(row["requirements"])) != len(row["requirements"]):
            fail(f"clause-coverage: {cid} lists a requirement twice")
        if kind == "CARRIED":
            if not normative:
                fail(f"clause-coverage: {cid} is CARRIED but its section {heading!r} is not normative")
            if not row["requirements"]:
                fail(f"clause-coverage: CARRIED {cid} lists no requirement")
            for rid in row["requirements"]:
                if rid not in reqs:
                    fail(f"clause-coverage: {cid} names unknown requirement {rid}")
                elif heading not in reqs[rid]["source_sections"]:
                    fail(f"clause-coverage: {cid} names {rid}, which does not cite {heading!r}")
                else:
                    carried.add(rid)
        else:
            if row["requirements"]:
                fail(f"clause-coverage: {kind} {cid} must list no requirement")
            if not row["reason"].strip():
                fail(f"clause-coverage: {kind} {cid} gives no reason")
            if kind == "NOT_CARRIED" and not normative:
                fail(f"clause-coverage: {cid} is NOT_CARRIED but its section {heading!r} is not normative")
            if normative:
                problem = _decision_problem(row["decision_ref"], cid, decisions, baseline_digests, read_file)
                if problem:
                    fail(f"clause-coverage: {kind} {cid} in normative section {heading!r} {problem}")
    for rid, row in sorted(reqs.items()):
        if row["obligation"] == "MANDATORY" and rid not in carried:
            fail(f"clause-coverage: mandatory {rid} carries no plan clause")
    return errors


def _decision_problem(ref: str, cid: str, decisions: list[dict[str, Any]],
                      baseline_digests: set[str], read_file: ReadFile) -> str | None:
    """Why ``ref`` does not authorize leaving clause ``cid`` uncarried, or None."""
    if not DECISION_ID.fullmatch(ref):
        return f"needs an APPROVED decision register ID as decision_ref, not {ref!r}"
    rows = [d for d in decisions if d.get("id") == ref]
    if len(rows) != 1 or rows[0].get("status") != "APPROVED":
        return f"cites {ref}, which is not exactly one APPROVED decision register row"
    pattern = re.compile(r"(?<![A-Za-z0-9-])" + re.escape(cid) + r"(?![0-9])")
    for path in rows[0].get("evidence", []):
        data = read_file(path) if isinstance(path, str) and _safe_relative(path) else None
        if data is None:
            continue
        text = data.decode("utf-8", "replace")
        if pattern.search(text) and any(digest in text for digest in baseline_digests):
            return None
    return (f"cites {ref}, whose evidence does not name {cid} together with the digest "
            "of a recorded clause inventory baseline")


def _inventory_rows(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, dict) or not isinstance(value.get("clauses"), list):
        raise InvalidRecord("prior clause inventory must be an object with a clauses array")
    return value["clauses"]


def _safe_relative(path: str) -> bool:
    p = Path(path)
    return bool(path) and not p.is_absolute() and ".." not in p.parts and "\\" not in path and ":" not in path


def _requirement_rows(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise InvalidRecord("prior baseline must be an array of records with string id")
    return value


def _check_history(history: dict[str, Any], requirements: list[dict[str, Any]],
                   req_bytes: bytes, read_file: ReadFile, path: str = REQUIREMENTS,
                   label: str = "change-control", rows_of: Callable[[Any], list[dict[str, Any]]] = _requirement_rows,
                   ) -> list[str]:
    """Baseline change control for the requirement register or the clause inventory.

    ``rows_of`` extracts the ID-keyed rows from a parsed baseline file; ``label``
    prefixes every message so the two histories are told apart.
    """
    errors: list[str] = []
    fail = errors.append
    baselines = history["baselines"]
    versions = [b["version"] for b in baselines]
    for version in _duplicates(versions):
        fail(f"{label}: duplicate baseline version {version}")
    current = [b for b in baselines if b["status"] != "SUPERSEDED"]
    if len(current) != 1:
        fail(f"{label}: expected exactly one current baseline, found {len(current)}")
        return errors
    cur = current[0]
    if cur["path"] != path:
        fail(f"{label}: current baseline path must be {path}")
    if (hashlib.sha256(req_bytes).hexdigest(), len(req_bytes)) != (cur["sha256"], cur["bytes"]):
        fail(f"{label}: {Path(path).name} differs from the current baseline digest; record the change")
    by_version = {b["version"]: b for b in baselines}
    prior_rows: dict[str, list[dict[str, Any]]] = {}
    for b in baselines:
        if b["status"] != "SUPERSEDED":
            continue
        if b["superseded_by"] not in by_version:
            fail(f"{label}: baseline {b['version']} superseded by unknown {b['superseded_by']!r}")
        if not b["decision_refs"]:
            fail(f"{label}: superseded baseline {b['version']} has no decision history")
        data = read_file(b["path"])
        if data is None:
            fail(f"{label}: prior baseline {b['version']} file {b['path']} is missing")
            continue
        if (hashlib.sha256(data).hexdigest(), len(data)) != (b["sha256"], b["bytes"]):
            fail(f"{label}: prior baseline {b['version']} bytes differ from its recorded digest")
            continue
        try:
            rows = rows_of(parse_json(data))
            if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in rows):
                raise InvalidRecord("prior baseline must be an array of records with string id")
            prior_rows[b["version"]] = rows
        except InvalidRecord as exc:
            fail(f"{label}: prior baseline {b['version']} unreadable: {exc}")
    for ref in [r for b in baselines for r in b["decision_refs"]]:
        if read_file(ref) is None:
            fail(f"{label}: decision record {ref} does not exist")

    retired_ever: set[str] = set()
    for t in history["transitions"]:
        retired_ever |= {c["id"] for c in t["changes"] if c["change"] == "RETIRED"}
    current_rows = {r["id"]: r for r in requirements}
    for rid in sorted(retired_ever & set(current_rows)):
        fail(f"{label}: retired ID {rid} is reused")

    latest = [t for t in history["transitions"] if t["to_version"] == cur["version"]]
    if len(latest) != 1:
        fail(f"{label}: expected one transition into current version {cur['version']}, found {len(latest)}")
        return errors
    t = latest[0]
    if t["from_version"] not in prior_rows:
        if t["from_version"] in by_version and by_version[t["from_version"]]["status"] == "SUPERSEDED":
            return errors  # already reported above
        fail(f"{label}: transition source {t['from_version']} is not a stored superseded baseline")
        return errors
    if not t["decision_refs"]:
        fail(f"{label}: transition {t['from_version']}->{t['to_version']} has no decision record")
    prior = {r["id"]: r for r in prior_rows[t["from_version"]]}
    changes: dict[str, dict[str, Any]] = {}
    for c in t["changes"]:
        if c["id"] in changes:
            fail(f"{label}: duplicate change entry for {c['id']}")
        changes[c["id"]] = c
    for rid in sorted(set(prior) | set(current_rows) | set(changes)):
        old, new, c = prior.get(rid), current_rows.get(rid), changes.get(rid)
        kind = c["change"] if c else None
        if old is not None and new is None:
            if kind != "RETIRED":
                fail(f"{label}: {rid} dropped from the baseline without a RETIRED entry")
            elif c["prior_sha256"] != row_digest(old):
                fail(f"{label}: RETIRED {rid} does not bind the prior row digest")
        elif old is None and new is not None:
            if kind != "ADDED":
                fail(f"{label}: {rid} added without an ADDED entry")
            elif c["current_sha256"] != row_digest(new):
                fail(f"{label}: ADDED {rid} does not bind the current row digest")
        elif old is not None and new is not None:
            if row_digest(old) == row_digest(new):
                if c is not None:
                    fail(f"{label}: unchanged {rid} has a stale {kind} entry")
                continue
            if kind != "MODIFIED":
                what = "title changed" if old.get("title") != new.get("title") else "row changed"
                fail(f"{label}: {rid} {what} without a MODIFIED entry")
                continue
            if (c["prior_sha256"], c["current_sha256"]) != (row_digest(old), row_digest(new)):
                fail(f"{label}: MODIFIED {rid} does not bind prior and current row digests")
            removed = sorted(set(old.get("evidence", [])) - set(new.get("evidence", [])))
            declared = {e["path"] for e in c["evidence_removed"] if e["reason"].strip()}
            for evidence in removed:
                if evidence not in declared:
                    fail(f"deleted-evidence: {rid} dropped evidence {evidence} without a declared reason")
            for evidence in sorted(declared - set(removed)):
                fail(f"{label}: {rid} declares removal of {evidence}, which was not removed")
        else:
            fail(f"{label}: change entry for {rid}, which is in neither baseline")
        if c is not None and kind in ("ADDED", "MODIFIED", "RETIRED") and not c["reason"].strip():
            fail(f"{label}: {kind} {rid} has no reason")
    return errors


def check_traceability(root: Path) -> Result:
    """Check the repository at ``root`` (read-only)."""
    root = root.resolve()

    def resolve(path: str) -> Path | None:
        if not _safe_relative(path):
            return None
        candidate = root / path
        if any(p.is_symlink() for p in (candidate, *candidate.parents) if p != root and p.is_relative_to(root)):
            return None
        return candidate if candidate.resolve().is_relative_to(root) else None

    def read_file(path: str) -> bytes | None:
        candidate = resolve(path)
        try:
            return candidate.read_bytes() if candidate is not None and candidate.is_file() else None
        except OSError:
            return None

    def file_exists(path: str) -> bool:
        candidate = resolve(path)
        return candidate is not None and candidate.is_file()

    config_bytes = read_file(CONFIG)
    try:
        pinned = parse_json(config_bytes)["source_plan_sha256"] if config_bytes else None
    except (InvalidRecord, KeyError, TypeError):
        pinned = None
    if not isinstance(pinned, str):
        return Result(("malformed: config/project.json lacks source_plan_sha256",), ())
    return check_model(read_file, file_exists, pinned)
