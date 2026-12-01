# DEC-008: Delegated decision on the AMD-003 control changes

- **Decision ID:** `DEC-008`
- **Decided by:** the `/root` orchestrator context of [Perplexity conversation 65871d7d-a719-4d05-90b4-eec92002e7cc](https://www.perplexity.ai/computer/tasks/65871d7d-a719-4d05-90b4-eec92002e7cc), acting as disclosed delegate under AMD-002 and DEC-004 (`governance/decisions/delegated-authority.json`)
- **Recorded by:** Computer assistant, AMD-003 author context (`/root/host_amendment_author`). The recorder only transcribes; it did not make this decision.
- **Date:** 2026-11-30 (US/Eastern), relayed in `/root`'s remediation message for review F-1. No exact time or signature is asserted.
- **Status:** APPROVED
- **Machine record:** `governance/decisions/DEC-008-amd003-control-changes.json` (per-file scope with S1 and current SHA-256)
- **Basis review:** `governance/reviews/AMD-003-independent-review.md`, commit `f0204196ffdcbac15dd9518c4db557741735c203`

## Decision text (verbatim, as relayed by `/root`)

> Delegated decision under AMD-002/DEC-004 by the /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the AMD-003 author context and from the independent reviewer. Approved: (1) post-closure supersession of exactly the eight listed WP-001 S1 files, each bound to its S1 and current SHA-256, solely to implement AMD-003 host portability; no other frozen file may be superseded under this decision; (2) scoping of open D1/D2 blocking to the package named in blocking_gate plus every package that transitively depends on it (per F-3); all non-WP gate values continue to block every package. Not approved: any closure, any change to S1-S4 order, independence or evidence tiers. Basis: AMD-003 portability need and review f020419.

## What this replaces

APR-005 is the principal's decision on the verification host and on isolated installs. It does not cover these two governance-control changes, so it is no longer cited as their authority. Review F-1 found that the earlier supersession list named APR-005 for them, and that the checker accepted any amendment approval record for any frozen file.

## How the checker binds it

`tools/check_wp001_delivery.py` accepts a changed WP-001 S1 file only if all of the following hold:

- its supersession entry names this record;
- this record lists that exact path with the same S1 and current digests;
- the decisions register has DEC-008 as APPROVED and citing this record.

A scope row with no matching entry is reported. Any other frozen file needs its own decision.

## Limits

This decision is delegated, not the principal's personal review. The eight current digests in the machine record were computed by the recording author context at the remediation commit, and `/root` approved the file list, not each digest by hand. No closure, stage exit, independence change, evidence-tier change, DEV-003 verification or risk acceptance follows from it.

## Notes

- **O-1 (D4, informational, non-blocking), from the delta review**
  (`governance/reviews/AMD-003-delta-review.md`, commit `9c3db940e9d0d0c5013bdb7b18b425f5521b7cbf`): `/root` is a context separate from the author, as
  AMD-002 requires, but it also directs the author and the reviewer, and it
  drafted this decision from review F-1. This is disclosed above and is
  permissible under AMD-002, because the decision covers only non-reserved
  governance-control scope. Owner: Michael Maillet, who may optionally confirm
  DEC-008 personally. No change is required for verification. Not confirmed by
  the principal as of this note.
- The delta review independently recomputed all sixteen S1 and current
  digests in the machine record and found that they match.
