# AMD-003: HP Windows desktop as an authorized local verification host

Status: RATIFIED by the principal's recorded decision in APR-005.
Principal and ultimate authority: Michael Maillet.
Baseline: charter, AMD-001 and AMD-002 at the digests in
`governance/charter/ACTIVE-BASELINE.json`, source commit
`cf594667c8c81f978baa8b8806c1cb4aaef70085`.
Drafted by: Computer assistant as disclosed delegate (AMD-002), codifying only
the principal's two recorded answers. The principal did not review this text
line by line; see APR-005 for the binding basis.

## Conflict

AMD-001 names the laptop as the only place the authoritative local acceptance
procedure runs, and records Windows as DEFERRED. APR-004 restates WP-002's
boundary as "strictly local on laptop", with no package installs. On
2026-11-30 the laptop (`pop-os`) was offline and only the HP desktop was
reachable, while later work packages need pinned third-party tools.

## Replacement rule: authorized verification hosts

Where the charter, AMD-001, APR-004 or a lower record says tests or the
acceptance procedure run "on the laptop", read "on an authorized local
verification host". The authorized hosts are:

1. the laptop named in AMD-001; and
2. the principal's HP OMEN desktop, observed as Windows 11 with Windows
   PowerShell 5.1, Python 3.14.0 and Git 2.51.2.

On the HP desktop every verification run uses a new per-run scratch directory
holding a fresh `git clone` of the exact pushed commit under test. The gate
runs from that clone and the scratch directory is deleted afterwards. Raw run
directories are brought back and preserved in the repository as evidence.
Every manifest records the host's Python, platform and machine strings, so
evidence from the two hosts stays distinguishable.

GitHub stays remote source control only. Pushing a branch so the HP host can
clone the exact commit is a source-control transfer. It is not a hosted check:
no workflow, runner, hosted CI, scheduled remote scan or branch-check service
is added, and no `.github/workflows` file is permitted.

## Isolated pinned tool installs

The principal authorized isolated installs of the tools later packages need
(Hypothesis, CrossHair, Z3, cvc5, SymPy, Lean and similar). Each install must:

- pin an exact version, and a digest where the distribution provides one;
- go only into a project virtual environment or a project toolchain
  directory, never system-wide or into a shared user site-packages;
- be recorded in the license inventory and the TCB register, with version,
  source, location and license, before any gate or package relies on it;
- happen as a separate recorded provisioning step. The gate itself still
  downloads nothing and makes no network calls (AMD-001).

This authorizes no particular tool. The license policy, the package's own
scope approval and the deferred-validation entries still apply. An install
outside these limits stays prohibited.

## Preserved controls and limitations

No change to S1-S4 order, independent audit, delegated-decision limits,
E0-E6 governance, finding rules or retention. Self-review is still not S2.
Windows becomes a verification host. It does not become a supported release
platform: DEFER-006 (Windows supported-platform verification, WP-004) stays
open. A passing run on one host does not show equivalence with the other.
Cross-host equivalence needs a matching source fingerprint and its own
recorded comparison.

A source-fingerprint algorithm change that makes fingerprints portable across
hosts (Git's view of the executable bit, forward-slash paths) is a governed
TCB change. It gets a new algorithm id, a new local-run schema version and
regression tests. Historical manifests keep their original schema.

The same user controls both hosts, the scratch clone and the logs. Unsigned
digests do not authenticate provenance against that user.

## Expiry, reassessment and rollback

Reassess before public release, before adding any remote capability, when a
host's OS or toolchain changes materially, or if the principal narrows the
grant. Rollback: the principal revokes this amendment prospectively and
evidence produced under it stays as history. Nothing is backdated.
