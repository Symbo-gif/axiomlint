"""WP-002 S3 regression tests: clause-level plan coverage, wider vague-word scan,
abstention-reason registry (FIND-WP002-S2-001, -007, -010), and decision-backed
clause dispositions under baseline change control (FIND-WP002-S3D-001).

The checker runs over an in-memory view of the repository; real files are only
read. Author tests, not an independent review.
"""

import copy
import hashlib
import json
import re
import unittest
from pathlib import Path

from axiomlint.traceability import (
    CLAUSE_HISTORY, CLAUSES, CONFIG, DECISIONS, HISTORY, PLAN, REQUIREMENTS, TRACE, check_model,
    plan_clauses, row_digest, vague_terms,
)

ROOT = Path(__file__).resolve().parents[1]
PINNED = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))["source_plan_sha256"]


class View:
    """Read-only repository view with in-memory overrides and deletions."""

    def __init__(self):
        self.overrides = {}
        self.deleted = set()

    def read_file(self, path):
        if path in self.deleted:
            return None
        if path in self.overrides:
            return self.overrides[path]
        target = ROOT / path
        return target.read_bytes() if target.is_file() else None

    def file_exists(self, path):
        return self.read_file(path) is not None

    def load(self, path):
        return json.loads(self.read_file(path).decode("utf-8"))

    def put(self, path, value):
        self.overrides[path] = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    def put_requirements(self, rows):
        """Write rows and rebind the current-baseline digest and row digests."""
        self.put(REQUIREMENTS, rows)
        data = self.overrides[REQUIREMENTS]
        history = self.load(HISTORY)
        current = [b for b in history["baselines"] if b["status"] != "SUPERSEDED"][0]
        current["sha256"], current["bytes"] = hashlib.sha256(data).hexdigest(), len(data)
        by_id = {r["id"]: r for r in rows}
        changes = history["transitions"][-1]["changes"]
        changes[:] = [c for c in changes if c["id"] in by_id or c["change"] == "RETIRED"]
        for change in changes:
            if change["id"] in by_id and change["change"] in ("ADDED", "MODIFIED"):
                change["current_sha256"] = row_digest(by_id[change["id"]])
        self.put(HISTORY, history)

    def put_clauses(self, inventory):
        """Write the inventory as a new recorded baseline, the way a real edit must.

        The current baseline's bytes are kept under baselines/, it becomes
        SUPERSEDED, and a transition lists every changed clause.
        """
        history = self.load(CLAUSE_HISTORY)
        current = [b for b in history["baselines"] if b["status"] != "SUPERSEDED"][0]
        old = self.read_file(CLAUSES)
        kept = f"governance/requirements/baselines/clause-inventory-{current['version']}.json"
        self.overrides[kept] = old
        version = f"{current['version']}.t"
        current.update(status="SUPERSEDED", path=kept, superseded_by=version)
        self.put(CLAUSES, inventory)
        data = self.overrides[CLAUSES]
        history["baselines"].append(dict(current, version=version, path=CLAUSES, status="DRAFT", superseded_by="",
                                         sha256=hashlib.sha256(data).hexdigest(), bytes=len(data)))
        prior = {c["id"]: c for c in json.loads(old)["clauses"]}
        now = {c["id"]: c for c in inventory["clauses"]}
        changes = []
        for cid in sorted(set(prior) | set(now)):
            a, b = prior.get(cid), now.get(cid)
            if a is not None and b is not None and row_digest(a) == row_digest(b):
                continue
            changes.append({"id": cid, "change": "MODIFIED" if a and b else ("ADDED" if b else "RETIRED"),
                            "prior_sha256": row_digest(a) if a else "", "current_sha256": row_digest(b) if b else "",
                            "reason": "test fixture", "evidence_removed": []})
        history["transitions"].append({"from_version": current["version"], "to_version": version,
                                       "decision_refs": current["decision_refs"], "changes": changes})
        self.put(CLAUSE_HISTORY, history)

    def check(self):
        return check_model(self.read_file, self.file_exists, PINNED)


def clause_errors(result, fragment=""):
    return [e for e in result.errors if e.startswith("clause-coverage:") and fragment in e]


def control_errors(result, fragment=""):
    return [e for e in result.errors if e.startswith("clause-change-control:") and fragment in e]


class ExtractorTests(unittest.TestCase):
    def test_list_items_table_rows_fences_and_sentences(self):
        text = (
            "# Title\n\nIntro one. Intro two.[^1] next lower stays.\n\n## A\n"
            "- item. Still one clause.\n1. numbered\n| h | g |\n|---|---|\n| x | y |\n"
            "```\nignored. Also ignored.\n```\nLast?\n"
        )
        self.assertEqual(plan_clauses(text), [
            ("Title", "Intro one."), ("Title", "Intro two.[^1] next lower stays."),
            ("A", "- item. Still one clause."), ("A", "1. numbered"), ("A", "| h | g |"),
            ("A", "| x | y |"), ("A", "Last?"),
        ])

    def test_repository_inventory_lists_every_plan_clause_in_order(self):
        view = View()
        inventory = view.load(CLAUSES)
        clauses = plan_clauses(view.read_file(PLAN).decode("utf-8"))
        self.assertEqual([(c["heading"], c["text"]) for c in inventory["clauses"]], clauses)
        self.assertEqual([c["id"] for c in inventory["clauses"]],
                         [f"CL-{i:03d}" for i in range(1, len(clauses) + 1)])


class RepositoryClauseTests(unittest.TestCase):
    def test_repository_has_no_clause_errors(self):
        self.assertEqual(clause_errors(View().check()), [])

    def test_every_mandatory_requirement_carries_a_clause(self):
        view = View()
        carried = {r for c in view.load(CLAUSES)["clauses"] for r in c["requirements"]}
        mandatory = {r["id"] for r in view.load(REQUIREMENTS) if r["obligation"] == "MANDATORY"}
        self.assertEqual(mandatory - carried, set())

    def test_declarations_reproduce_their_plan_section_verbatim(self):
        """REQ-GOV-017: every clause of a WP-NNN plan section appears in WP-NNN.md."""
        clauses = plan_clauses((ROOT / PLAN).read_text(encoding="utf-8"))
        seen = set()
        for heading, text in clauses:
            match = re.match(r"WP-(\d{3}) ", heading)
            if not match:
                continue
            seen.add(match.group(1))
            declaration = (ROOT / f"governance/work-packages/WP-{match.group(1)}.md").read_text(encoding="utf-8")
            self.assertIn(text, declaration, f"WP-{match.group(1)}: {text[:60]}")
        self.assertEqual(len(seen), 36)

    def test_altered_declaration_clause_is_detected(self):
        declaration = (ROOT / "governance/work-packages/WP-012.md").read_text(encoding="utf-8")
        clause = next(t for h, t in plan_clauses((ROOT / PLAN).read_text(encoding="utf-8"))
                      if h.startswith("WP-012 ") and t.startswith("**Acceptance evidence:**"))
        altered = declaration.replace("no “proved correct” wording", "")
        self.assertNotEqual(altered, declaration)
        self.assertNotIn(clause, altered)


class ClauseNegativeTests(unittest.TestCase):
    def setUp(self):
        self.view = View()
        self.inventory = self.view.load(CLAUSES)
        self.rows = self.view.load(REQUIREMENTS)
        self.trace = self.view.load(TRACE)

    def clause(self, fragment):
        return next(c for c in self.inventory["clauses"] if fragment in c["text"])

    def test_dropped_inventory_row(self):
        del self.inventory["clauses"][100]
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "does not match the plan clauses"))

    def test_modified_clause_text(self):
        c = self.clause("explicit syscall/container policy")
        c["text"] = c["text"].replace(", and explicit syscall/container policy", "")
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "does not match the plan clauses"))

    def test_plan_clause_added_to_plan(self):
        self.view.overrides[PLAN] = self.view.read_file(PLAN) + b"\nNew obligation.\n"
        result = self.view.check()
        self.assertTrue(clause_errors(result, "1 plan clause(s) not listed"))

    def test_dropped_only_row_for_a_clause(self):
        """Dropping REQ-ROLLBACK-012 (with consistent reverse links) leaves its clause uncarried."""
        rid = "REQ-ROLLBACK-012"
        self.rows = [r for r in self.rows if r["id"] != rid]
        for s in self.trace["plan_sections"]:
            s["requirements"] = [x for x in s["requirements"] if x != rid]
        for p in self.trace["packages"]:
            p["owned"] = [x for x in p["owned"] if x != rid]
        self.view.put(TRACE, self.trace)
        self.view.put_requirements(self.rows)
        result = self.view.check()
        self.assertTrue(clause_errors(result, f"names unknown requirement {rid}"))
        # Removing the ID from the clause too still fails: the clause is CARRIED by nothing
        # but REQ-GOV-017, so only an explicit disposition change could hide it.
        c = self.clause("Remove from gates and retain advisory artifacts")
        c["requirements"] = []
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "lists no requirement"))

    def test_mandatory_requirement_without_clause(self):
        for c in self.inventory["clauses"]:
            if "REQ-GOV-019" in c["requirements"]:
                c.update(disposition="NON_NORMATIVE", requirements=[], reason="test")
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "mandatory REQ-GOV-019 carries no plan clause"))

    def test_clause_names_row_that_does_not_cite_its_heading(self):
        self.clause("Analyzed code may be adversarial").update(
            disposition="CARRIED", requirements=["REQ-FUNC-002"], reason="")
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "REQ-FUNC-002, which does not cite"))

    def test_non_normative_clause_needs_reason(self):
        self.clause("Analyzed code may be adversarial")["reason"] = ""
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "gives no reason"))

    def test_not_carried_needs_a_decision_register_id(self):
        c = self.clause("Analyzed code may be adversarial")
        c.update(disposition="NOT_CARRIED", reason="x", decision_ref="governance/approvals/APR-999.md")
        self.view.put_clauses(self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "needs an APPROVED decision register ID"))

    def test_carried_clause_in_non_normative_section(self):
        c = next(c for c in self.inventory["clauses"] if c["heading"] == "References")
        c.update(disposition="CARRIED", requirements=["REQ-GOV-001"], reason="")
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "is not normative"))

    def test_requirement_listed_twice(self):
        self.clause("Static-only mode must be available")["requirements"] += ["REQ-SAFE-003"]
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "lists a requirement twice"))

    def test_wrong_algorithm_or_plan_identity(self):
        self.inventory["algorithm"] = "other"
        self.inventory["plan"]["sha256"] = "0" * 64
        self.view.put(CLAUSES, self.inventory)
        result = self.view.check()
        self.assertTrue(clause_errors(result, "algorithm"))
        self.assertTrue(clause_errors(result, "plan identity"))

    def test_missing_inventory_is_malformed(self):
        self.view.deleted.add(CLAUSES)
        result = self.view.check()
        self.assertTrue(any(e.startswith("malformed:") and CLAUSES in e for e in result.errors))
        self.assertEqual(result.verdict, "FAIL")


class DecisionBackedDispositionTests(unittest.TestCase):
    """FIND-WP002-S3D-001: an uncarried clause in a normative section needs an APPROVED decision.

    Edits go through put_clauses, so change control is satisfied and only the
    decision rule can catch them.
    """

    def setUp(self):
        self.view = View()
        self.inventory = self.view.load(CLAUSES)

    def clause(self, cid):
        return next(c for c in self.inventory["clauses"] if c["id"] == cid)

    def relabel_cl100(self, disposition, decision_ref):
        self.clause("CL-100").update(disposition=disposition, requirements=[], reason="background",
                                     decision_ref=decision_ref)
        self.view.put_clauses(self.inventory)
        result = self.view.check()
        self.assertEqual(control_errors(result), [])
        return [e for e in clause_errors(result) if "CL-100" in e]

    def add_decision(self, did, status, text):
        register = self.view.load(DECISIONS)
        evidence = f"governance/decisions/{did}-fixture.md"
        self.view.overrides[evidence] = text.encode("utf-8")
        register.append({"id": did, "category": "DECISION", "status": status, "severity": "NA", "owner": "fixture",
                         "summary": "fixture", "requirements": [], "evidence": [evidence], "disposition": "fixture",
                         "blocking_gate": "WP-002", "approval_ref": evidence})
        self.view.put(DECISIONS, register)

    def recorded_digest(self):
        return self.view.load(CLAUSE_HISTORY)["baselines"][0]["sha256"]

    def test_k02_non_normative_relabel_without_decision_fails(self):
        errors = self.relabel_cl100("NON_NORMATIVE", "")
        self.assertTrue(any("needs an APPROVED decision register ID" in e for e in errors), errors)

    def test_k05_not_carried_citing_an_arbitrary_file_fails(self):
        errors = self.relabel_cl100("NOT_CARRIED", "README.md")
        self.assertTrue(any("not 'README.md'" in e for e in errors), errors)

    def test_missing_or_unapproved_decision_fails(self):
        for ref in ("DEC-999", "DEC-001"):
            with self.subTest(ref=ref):
                self.view, self.inventory = View(), View().load(CLAUSES)
                errors = self.relabel_cl100("NON_NORMATIVE", ref)
                self.assertTrue(any("not exactly one APPROVED decision register row" in e for e in errors), errors)

    def test_approved_decision_that_does_not_name_the_clause_fails(self):
        errors = self.relabel_cl100("NON_NORMATIVE", "DEC-015")
        self.assertTrue(any("does not name CL-100" in e for e in errors), errors)

    def test_decision_naming_the_clause_without_a_recorded_digest_fails(self):
        self.add_decision("DEC-998", "APPROVED", "CL-100 is background. Inventory digest " + "0" * 64)
        errors = self.relabel_cl100("NON_NORMATIVE", "DEC-998")
        self.assertTrue(any("does not name CL-100" in e for e in errors), errors)

    def test_decision_naming_a_longer_id_does_not_count(self):
        self.add_decision("DEC-998", "APPROVED", f"CL-1000 and CL-1001; inventory {self.recorded_digest()}")
        errors = self.relabel_cl100("NON_NORMATIVE", "DEC-998")
        self.assertTrue(any("does not name CL-100" in e for e in errors), errors)

    def test_pending_decision_naming_clause_and_digest_fails(self):
        self.add_decision("DEC-998", "PENDING", f"CL-100; inventory {self.recorded_digest()}")
        errors = self.relabel_cl100("NON_NORMATIVE", "DEC-998")
        self.assertTrue(any("not exactly one APPROVED" in e for e in errors), errors)

    def test_approved_decision_naming_clause_and_digest_passes(self):
        # Positive control: the rule is satisfiable, so the failures above are not vacuous.
        self.add_decision("DEC-998", "APPROVED", f"CL-100 is background; inventory {self.recorded_digest()}")
        self.assertEqual(self.relabel_cl100("NON_NORMATIVE", "DEC-998"), [])

    def test_dec_015_clause_without_its_decision_ref_fails(self):
        self.clause("CL-001")["decision_ref"] = ""
        self.view.put_clauses(self.inventory)
        self.assertTrue(clause_errors(self.view.check(), "NON_NORMATIVE CL-001 in normative section"))

    def test_repository_cites_dec_015_for_exactly_the_20_clauses(self):
        cited = sorted(c["id"] for c in self.inventory["clauses"] if c["decision_ref"])
        self.assertEqual(cited, [f"CL-{n:03d}" for n in (1, 20, 21, 31, 32, 46, 56, 63, 64, 89, 92, 99, 106, 110, 113,
                                                         128, 170, 187, 192, 270)])
        self.assertEqual({c["decision_ref"] for c in self.inventory["clauses"] if c["decision_ref"]}, {"DEC-015"})


class ClauseChangeControlTests(unittest.TestCase):
    """FIND-WP002-S3D-001: the clause inventory is under baseline change control."""

    def setUp(self):
        self.view = View()
        self.inventory = self.view.load(CLAUSES)
        self.inventory["clauses"][99]["reason"] = "edited reason"

    def test_repository_has_no_change_control_errors(self):
        self.assertEqual(control_errors(View().check()), [])

    def test_inventory_edit_without_history_fails(self):
        self.view.put(CLAUSES, self.inventory)
        self.assertTrue(control_errors(self.view.check(),
                                       "clause-inventory.json differs from the current baseline digest"))

    def test_recorded_edit_passes(self):
        self.view.put_clauses(self.inventory)
        self.assertEqual(control_errors(self.view.check()), [])

    def test_missing_change_entry_fails(self):
        self.view.put_clauses(self.inventory)
        history = self.view.load(CLAUSE_HISTORY)
        history["transitions"][-1]["changes"] = []
        self.view.put(CLAUSE_HISTORY, history)
        cid = self.inventory["clauses"][99]["id"]
        self.assertTrue(control_errors(self.view.check(), f"{cid} row changed without a MODIFIED entry"))

    def test_prior_baseline_bytes_are_bound(self):
        self.view.overrides["governance/requirements/baselines/clause-inventory-0.1.json"] = b"{}\n"
        self.assertTrue(control_errors(self.view.check(), "prior baseline 0.1 bytes differ"))

    def test_missing_history_is_malformed(self):
        self.view.deleted.add(CLAUSE_HISTORY)
        result = self.view.check()
        self.assertTrue(any(e.startswith("malformed:") and CLAUSE_HISTORY in e for e in result.errors))
        self.assertEqual(result.verdict, "FAIL")

    def test_requirement_change_control_messages_keep_their_label(self):
        rows = self.view.load(REQUIREMENTS)
        rows[0]["title"] += " edited"
        self.view.put(REQUIREMENTS, rows)
        result = self.view.check()
        self.assertIn("change-control: requirements.json differs from the current baseline digest; record the change",
                      result.errors)


class VagueWordTests(unittest.TestCase):
    def test_s2_examples_and_inflections_are_listed(self):
        for text in ("a small function", "compact patches", "when unsafe", "a safe default", "rigorous review",
                     "complete raw artifacts", "calibrated verdicts", "too large for Git",
                     "the strongest comparator", "runs safely", "smaller units", "completely",
                     "more rigorously", "easily", "the fastest"):
            self.assertTrue(vague_terms(text), text)

    def test_whole_words_and_defined_phrases(self):
        for text in ("normalize them misleadingly", "the run completes", "safety policy", "largest risk",
                     "the safe runner", "rejects unsafe paths"):
            self.assertEqual(vague_terms(text), [], text)
        self.assertEqual(vague_terms("an unsafe path"), ["unsafe"])

    def setUp(self):
        self.view = View()
        self.rows = self.view.load(REQUIREMENTS)

    def row(self, rid):
        return next(r for r in self.rows if r["id"] == rid)

    def test_acceptance_field_is_scanned(self):
        self.row("REQ-FUNC-002")["acceptance"] += " The output is robust."
        self.view.put_requirements(self.rows)
        self.assertTrue(any(e.startswith("untestable:") and "REQ-FUNC-002" in e for e in self.view.check().errors))

    def test_verification_field_is_scanned(self):
        self.row("REQ-FUNC-002")["verification"] = "A rigorous review"
        self.view.put_requirements(self.rows)
        self.assertTrue(any(e.startswith("untestable:") and "REQ-FUNC-002" in e for e in self.view.check().errors))

    def test_s2_rows_now_need_a_decision(self):
        trace = self.view.load(TRACE)
        open_by = {a["requirements"][0]: a["id"] for a in trace["ambiguities"]
                   if a["status"] == "OPEN_HUMAN_DECISION"}
        for rid, amb in (("REQ-FUNC-001", "AMB-020"), ("REQ-SAFE-003", "AMB-021"),
                         ("REQ-GOV-012", "AMB-022"), ("REQ-BENCH-016", "AMB-023")):
            self.assertEqual(open_by.get(rid), amb)
            self.assertEqual(self.row(rid)["human_decision"], "REQUIRED")
        trace["ambiguities"] = [a for a in trace["ambiguities"] if a["id"] != "AMB-021"]
        self.view.put(TRACE, trace)
        result = self.view.check()
        self.assertTrue(any("REQ-SAFE-003" in e for e in result.errors))


class AbstentionRegistryTests(unittest.TestCase):
    def test_func_006_is_open_ended(self):
        row = next(r for r in View().load(REQUIREMENTS) if r["id"] == "REQ-FUNC-006")
        self.assertIn("at least one reason", row["statement"])
        self.assertIn("registry", row["statement"])
        self.assertIn("recorded decision", row["statement"])
        self.assertNotIn("one reason from:", row["statement"])
        for reason in ("unsupported semantics", "insufficient specification", "conflicting evidence",
                       "timeout", "untrusted execution"):
            self.assertIn(reason, row["statement"])

    def test_s2_reviewed_draft_is_retained(self):
        data = (ROOT / "governance/requirements/drafts/requirements-0.2-s2-reviewed.json").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "cb7e7ca6736f1c786bea0a8c3c6c07486dc9f8da14b35b60401c2eee8af8b209")
        prior = {r["id"]: r for r in json.loads(data)}
        self.assertIn("one reason from:", prior["REQ-FUNC-006"]["statement"])


if __name__ == "__main__":
    unittest.main()
