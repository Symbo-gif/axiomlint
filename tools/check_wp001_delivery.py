"""WP-001 S1 artifact consistency only; never grants readiness or audit approval."""

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from axiomlint.authority import checked_file
from axiomlint.governance import REGISTERS, check as governance_check
from axiomlint.schema import InvalidRecord, load_json, validate

BASE = "governance/execution/WP-001/S1"
RECORD = f"{BASE}/record.json"
MANIFEST = f"{BASE}/artifacts.json"
SUPERSESSIONS = f"{BASE}/post-closure-supersessions.json"
ACTIVE = "governance/charter/ACTIVE-BASELINE.json"
CRITERIA = [
    "Approved charter", "Authority map", "License policy", "Claim glossary",
    "Amendment rules", "Exception rules", "Initialized decision/risk/finding/session registers",
    "Governance validator passing",
]
SNAPSHOT_OMITS = (
    "This manifest, mutable live registers/status, ignored logs, and post-commit pin receipts "
    "are excluded; the Git pin binds the complete author source"
)


def expected_paths(root: Path) -> list[str]:
    record = load_json(checked_file(root, RECORD))
    paths = {
        RECORD, record["handoff"], record["scope_authorization"], record["constitution"],
        record["frozen_brief"], "LICENSE", "README.md", "config/project.json",
        "governance/STATE.md", "governance/sessions/WP-001-S1.md",
        "governance/sessions/index.json", "governance/work-packages/index.json",
        "governance/work-packages/WP-001.md", "governance/requirements/requirements.json",
        "governance/approvals/APR-001-constitutional-ratification.json",
        "governance/approvals/APR-001-constitutional-ratification.md",
        "governance/charter/AMD-001-local-only.md", "governance/charter/AMD-002-delegated-decisions.md",
        f"{BASE}/scope-reconciliation.md", "docs/user-guide/S2-AUDIT-PROMPT.md",
        "tools/check_wp001_delivery.py", "tools/seal_wp001_handoff.py",
        "schemas/wp001-s1-delivery.schema.json", "schemas/wp001-materials.schema.json",
        "schemas/wp001-artifacts.schema.json", "schemas/wp001-handoff-pin.schema.json",
    }
    paths.update(f"governance/registers/{name}.json" for name in REGISTERS)
    paths.update(path.relative_to(root).as_posix() for path in (root / "governance/standards").glob("*.md"))
    for row in record["criteria"]:
        paths.update(row["artifacts"])
    # Live progress is not frozen forever by an author's S1 snapshot. The full
    # Git pin captures its original state; future valid stage records are not
    # evidence tampering merely because their status legitimately changes.
    mutable = {
        "README.md", "governance/STATE.md", "governance/sessions/WP-001-S1.md",
        "governance/sessions/index.json", "governance/work-packages/index.json",
        "governance/requirements/requirements.json",
        *(f"governance/registers/{name}.json" for name in REGISTERS),
    }
    return sorted(paths - mutable)


def snapshot(root: Path) -> dict:
    rows = []
    for relative in expected_paths(root):
        data = checked_file(root, relative).read_bytes()
        rows.append({"path": relative, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    return {
        "schema_version": "0.1", "kind": "AUTHOR_S1_ARTIFACT_SNAPSHOT",
        "omits": SNAPSHOT_OMITS,
        "files": rows,
    }


AUTHORITY_SCHEMA = "schemas/supersession-authority.schema.json"
# Supersession list schemas by version; 0.1 bytes are kept as history (DEC-011).
SUPERSESSION_SCHEMAS = {
    "0.1": "schemas/wp001-supersessions-0.1.schema.json",
    "0.2": "schemas/wp001-supersessions-0.2.schema.json",
    "0.3": "schemas/wp001-supersessions.schema.json",
}
DECISIONS = "governance/registers/decisions.json"
# Sealed index of every supersession authority record's bytes, bound when the
# record is first used (DEC-013 (a), FIND-WP002-S2-002).
SEAL = f"{BASE}/authority-seal.json"
SEAL_SCHEMA = "schemas/wp001-authority-seal.schema.json"


def supersession_scope(root: Path, authority: str, cache: dict[str, dict]) -> dict[str, dict]:
    """Per-file scope granted by one authorizing decision record.

    The record must validate as a supersession authority and be the evidence
    of an APPROVED decision in the register with the same id. Only the files
    it lists, at the digests it lists, are in scope (review F-1).
    """
    if authority not in cache:
        record = load_json(checked_file(root, authority))
        validate(record, load_json(root / AUTHORITY_SCHEMA))
        decisions = load_json(checked_file(root, DECISIONS))
        if not any(row["id"] == record["id"] and row["status"] == "APPROVED"
                   and authority in row["evidence"] for row in decisions):
            raise InvalidRecord(f"{authority}: no APPROVED register decision cites this record")
        scope: dict[str, dict] = {}
        for item in record["superseded_files"]:
            if item["path"] in scope:
                raise InvalidRecord(f"{authority}: lists {item['path']} twice")
            scope[item["path"]] = item
        cache[authority] = scope
    return cache[authority]


def load_all_authorities(root: Path, scopes: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    schema = load_json(root / AUTHORITY_SCHEMA)
    for row in load_json(checked_file(root, DECISIONS)):
        if row.get("status") != "APPROVED":
            continue
        for path in row.get("evidence", []):
            if not path.endswith(".json") or path in scopes:
                continue
            try:
                record = load_json(checked_file(root, path))
            except (InvalidRecord, OSError, ValueError) as exc:
                # Fail closed (DEC-013 (b)): unreadable evidence of an
                # APPROVED decision could be a hidden authority record.
                errors.append(f"S1 supersession authority invalid: {path}: unreadable approved evidence: {exc}")
                continue
            try:
                validate(record, schema)
            except InvalidRecord as exc:
                if isinstance(record, dict) and "superseded_files" in record:
                    errors.append(f"S1 supersession authority invalid: {path}: {exc}")
                continue  # not a supersession authority record
            try:
                supersession_scope(root, path, scopes)
            except (InvalidRecord, OSError, KeyError, ValueError) as exc:
                errors.append(f"S1 supersession authority invalid: {path}: {exc}")
    return errors


def chain_links(entry: dict) -> list[dict]:
    """Links of an entry's supersession chain, oldest first.

    An entry without a chain is a single link from the S1 snapshot to its
    authority (the 0.1 form). With a chain (DEC-011 addendum 2), every link
    binds the previous authority, the previous digest and the new digest.
    """
    if "chain" in entry:
        return entry["chain"]
    return [{"authority": entry["authority"], "previous_authority": MANIFEST,
             "previous_sha256": entry["s1_sha256"], "new_sha256": entry["current_sha256"]}]


def chain_problem(entry: dict, links: list[dict]) -> str | None:
    """Structural defect of an append-only chain, or None if it is well formed.

    A link marked ``"rollback": true`` (schema 0.3, DEC-013 (c)) must restore a
    digest that appears earlier in the chain, including the S1 bytes; every
    other link must reach a digest not seen before, so cycles and no-op links
    without an explicit rollback still fail.
    """
    first, last = links[0], links[-1]
    if (first["previous_authority"], first["previous_sha256"]) != (MANIFEST, entry["s1_sha256"]):
        return "does not start at the S1 snapshot bytes"
    for before, link in zip(links, links[1:]):
        if (link["previous_authority"], link["previous_sha256"]) != (before["authority"], before["new_sha256"]):
            return "is broken or skips a link"
    authorities = [link["authority"] for link in links]
    if len(set(authorities)) != len(authorities):
        return "repeats an authority"
    seen = [entry["s1_sha256"]]
    for link in links:
        if link.get("rollback", False):
            if link["new_sha256"] not in seen[:-1]:
                return "has a rollback link that does not restore an earlier digest"
        elif link["new_sha256"] in seen:
            return "is cyclic or has a no-op link"
        seen.append(link["new_sha256"])
    if (last["authority"], last["new_sha256"]) != (entry["authority"], entry["current_sha256"]):
        return "does not end at the entry's authority and current bytes"
    return None


def compare_snapshot(root: Path, manifest: dict, current: dict) -> list[str]:
    """The S1 snapshot stays byte-frozen; later changes need a ratified entry each.

    The file set must still match exactly. A file whose bytes differ from the
    S1 snapshot passes only if a supersession entry binds both the S1 and the
    current digest, and its authority record (an APPROVED delegated decision)
    lists that exact file at those exact digests. A file superseded more than
    once carries an append-only chain; each link must be granted by its own
    authority. Entries or scope rows that match nothing are reported, so
    neither list can drift.
    """
    errors: list[str] = []
    header = ("schema_version", "kind", "omits")
    if any(manifest.get(key) != current[key] for key in header) or (
        [row["path"] for row in manifest["files"]] != [row["path"] for row in current["files"]]
    ):
        return ["S1 artifact set/bytes/digests differ from the author snapshot"]
    entries: list[dict] = []
    if (root / SUPERSESSIONS).exists():
        record = load_json(checked_file(root, SUPERSESSIONS))
        version = record.get("schema_version") if isinstance(record, dict) else None
        if version not in SUPERSESSION_SCHEMAS:
            raise InvalidRecord(f"Unsupported S1 supersession schema version {version!r}")
        validate(record, load_json(root / SUPERSESSION_SCHEMAS[version]))
        entries = record["entries"]
    by_path: dict[str, dict] = {}
    for entry in entries:
        if entry["path"] in by_path:
            errors.append(f"Duplicate S1 supersession entry: {entry['path']}")
        by_path[entry["path"]] = entry
    scopes: dict[str, dict] = {}
    used: set[tuple[str, str]] = set()
    frozen = {row["path"]: row for row in manifest["files"]}
    for row in current["files"]:
        old = frozen[row["path"]]
        entry = by_path.pop(row["path"], None)
        unchanged = (old["sha256"], old["bytes"]) == (row["sha256"], row["bytes"])
        if unchanged and (entry is None or not chain_links(entry)[-1].get("rollback", False)):
            # Only a chain whose last link is an approved rollback to the S1
            # bytes may keep an entry for an unchanged file (DEC-013 (c)).
            if entry is not None:
                errors.append(f"Stale S1 supersession entry for unchanged file: {row['path']}")
            continue
        if entry is None:
            errors.append(f"S1 snapshot file changed without a ratified supersession: {row['path']}")
        elif (entry["s1_sha256"], entry["s1_bytes"]) != (old["sha256"], old["bytes"]):
            errors.append(f"S1 supersession does not bind the S1 bytes: {row['path']}")
        elif (entry["current_sha256"], entry["current_bytes"]) != (row["sha256"], row["bytes"]):
            errors.append(f"Stale S1 supersession entry, current bytes differ: {row['path']}")
        else:
            links = chain_links(entry)
            problem = chain_problem(entry, links)
            if problem:
                errors.append(f"S1 supersession chain {problem}: {row['path']}")
                continue
            # Each link must be granted by its own authority at the S1 digest and
            # that link's new digest; an earlier authority's scope row is used
            # only because a later link in this path's chain consumes it.
            for link in links:
                try:
                    granted = supersession_scope(root, link["authority"], scopes).get(row["path"])
                except (InvalidRecord, OSError, KeyError, ValueError) as exc:
                    errors.append(f"S1 supersession authority invalid for {row['path']}: {exc}")
                    break
                if granted is None:
                    errors.append(f"S1 supersession not in the authorizing record's scope: {row['path']}")
                    break
                if (granted["s1_sha256"], granted["current_sha256"]) != (old["sha256"], link["new_sha256"]):
                    errors.append(f"S1 supersession digests differ from the authorizing record: {row['path']}")
                    break
                used.add((link["authority"], row["path"]))
    for path in sorted(by_path):
        errors.append(f"S1 supersession entry names a file outside the snapshot: {path}")
    # Every APPROVED decision record that is a supersession authority is in
    # play, even if no entry cites it, so dropping (skipping) its link from a
    # chain leaves its scope row unused and fails (DEC-011 addendum 2).
    errors.extend(load_all_authorities(root, scopes))
    for authority, scope in sorted(scopes.items()):
        for path in sorted(scope):
            if (authority, path) not in used:
                errors.append(f"Authorizing record scope has no matching supersession: {path}")
    errors.extend(seal_errors(root, sorted(scopes)))
    return errors


def seal_errors(root: Path, authorities: list[str]) -> list[str]:
    """Hard errors (never warnings) where authority record bytes leave the seal.

    Every loaded supersession authority must appear in the sealed index with
    exactly its current SHA-256 and size, and the index may name nothing else.
    Scope is still loaded from the record, so an in-place rewrite is reported
    alongside every other error rather than masking them (DEC-013 (a), (1)).
    """
    try:
        seal = load_json(checked_file(root, SEAL))
        validate(seal, load_json(checked_file(root, SEAL_SCHEMA)))
    except (InvalidRecord, OSError, ValueError) as exc:
        return [f"S1 authority seal invalid or missing: {exc}"]
    errors: list[str] = []
    sealed: dict[str, dict] = {}
    for item in seal["records"]:
        if item["path"] in sealed:
            errors.append(f"S1 authority seal lists a record twice: {item['path']}")
        sealed[item["path"]] = item
    for authority in authorities:
        item = sealed.pop(authority, None)
        if item is None:
            errors.append(f"S1 authority record is not sealed: {authority}")
            continue
        try:
            data = checked_file(root, authority).read_bytes()
        except (InvalidRecord, OSError) as exc:
            errors.append(f"S1 authority record unreadable for seal check: {authority}: {exc}")
            continue
        if (hashlib.sha256(data).hexdigest(), len(data)) != (item["sha256"], item["bytes"]):
            errors.append(f"S1 authority record bytes differ from the seal (rewritten in place): {authority}")
    for path in sorted(sealed):
        errors.append(f"S1 authority seal names a record that is not a loaded authority: {path}")
    return errors


def check(root: Path = ROOT) -> list[str]:
    errors = governance_check(root)
    try:
        record = load_json(checked_file(root, RECORD))
        validate(record, load_json(root / "schemas/wp001-s1-delivery.schema.json"))
        if [row["id"] for row in record["criteria"]] != [f"WP-001-C{n:02d}" for n in range(1, 9)]:
            errors.append("S1 acceptance criteria are not exactly C01-C08 in order")
        if [row["criterion"] for row in record["criteria"]] != CRITERIA:
            errors.append("Original WP-001 acceptance criterion mapping changed")
        brief = checked_file(root, record["frozen_brief"]).read_bytes()
        if hashlib.sha256(brief).hexdigest() != record["frozen_brief_sha256"]:
            errors.append("Frozen S1 brief changed")
        for relative in (record["scope_authorization"], record["handoff"], record["constitution"]):
            checked_file(root, relative)
        materials = load_json(checked_file(root, "governance/licenses/foundation-materials.json"))
        validate(materials, load_json(root / "schemas/wp001-materials.schema.json"))
        license_record = materials["project_license"]
        if hashlib.sha256(checked_file(root, license_record["path"]).read_bytes()).hexdigest() != license_record["sha256"]:
            errors.append("Project license bytes differ from material inventory")
        manifest = load_json(checked_file(root, MANIFEST))
        validate(manifest, load_json(root / "schemas/wp001-artifacts.schema.json"))
        errors.extend(compare_snapshot(root, manifest, snapshot(root)))
        # Current live states are validated by the normative governance checker,
        # not forced forever to this historical author's IN_PROGRESS snapshot.
    except (InvalidRecord, OSError, UnicodeError, KeyError, ValueError, StopIteration) as exc:
        errors.append(f"S1 delivery: {exc}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    errors = check()
    for error in errors:
        print(error, file=sys.stderr)
    print(f"AUTHOR_DELIVERY={'FAIL' if errors else 'PASS'} criteria=8 "
          "readiness=PENDING_SEPARATE_CONTEXT s1=IN_PROGRESS s2=NOT_PERFORMED")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
