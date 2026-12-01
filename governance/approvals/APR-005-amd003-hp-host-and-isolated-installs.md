# APR-005: Principal Ratification of AMD-003 and Isolated Tool-Install Authorization

- **Approval ID:** `APR-005`
- **Principal:** Michael Maillet
- **Recorder:** Computer assistant (Phase-0 host-amendment author context), not impersonating the principal
- **Conversation:** [Perplexity conversation 65871d7d-a719-4d05-90b4-eec92002e7cc](https://www.perplexity.ai/computer/tasks/65871d7d-a719-4d05-90b4-eec92002e7cc)
- **Date:** 2026-11-30, 22:11 EST (minute precision, as relayed; no exact second or electronic signature is asserted)
- **Status:** APPROVED
- **Machine record:** `governance/approvals/APR-005-amd003-hp-host-and-isolated-installs.json`

## 1. Actual Principal Decisions

### Q1: Verification host
- **Question:** *"Your ratified AMD-001/APR-004 require all testing on your laptop, but pop-os is offline right now (only the HP is online). How should I proceed?"*
- **Principal Answer:** *"Use the HP PC"*
- **Option description shown to the principal:** *"Tests run on Windows via PowerShell; this adds Windows as a platform, which the docs currently mark as deferred"*

### Q2: Isolated tool installs
- **Question:** *"Later WPs need Hypothesis, CrossHair, Z3, cvc5, SymPy, Lean and similar tools, but APR-004 says no package installs. Do you authorize installing these, isolated per project?"*
- **Principal Answer:** *"Yes, isolated installs"*
- **Option description shown to the principal:** *"Pinned versions go into a project venv or toolchain dir, never system-wide, and each one is recorded in the license and TCB registers"*

In the same conversation the principal also asked that the project continue through all planned work packages using subagents. That request sets direction only. It does not approve any package scope, readiness or closure, and each package still needs its own gates.

## 2. AMD-003 Ratification

- **Amendment:** `governance/charter/AMD-003-hp-verification-host.md`
- **Amendment SHA-256:** `920b77becfad7a8105508e560e6569b8a4c04385957be1530184aedb50e6f546`
- **Baseline commit amended:** `cf594667c8c81f978baa8b8806c1cb4aaef70085`
- **Binding basis:** The Q1 answer is the principal's actual decision on the substance of AMD-003. The disclosed delegate drafted the amendment text to codify that answer, plus the procedure that makes it honest: a per-run scratch clone of the exact pushed commit, raw evidence preserved, GitHub as source control only. **The principal did not review the AMD-003 text line by line.** Anything in AMD-003 that goes beyond the Q1/Q2 answers and the existing ratified controls is not ratified, and it falls back to the stricter prior rule.
- **Disposition:** The HP OMEN desktop is an authorized local verification host alongside the laptop. Windows is a verification host only. DEFER-006 (supported-platform verification) stays open.

## 3. Isolated Pinned Tool-Install Authorization

- **Principal Directive:** *"Yes, isolated installs"* (Q2 above).
- **Exact scope:** Pinned versions of Hypothesis, CrossHair, Z3, cvc5, SymPy, Lean and similar tools needed by later work packages, installed only into a project virtual environment or a project toolchain directory, never system-wide. Each install is recorded in `governance/licenses/foundation-materials.json` and `governance/registers/tcb.json` (version, source, location, license) before anything relies on it.
- **Boundaries:** Provisioning is a separate recorded step. The local gate stays network-free and downloads nothing. This authorization adopts no specific tool and does not bypass the license policy or any package scope approval.
- **Supersedes in part:** APR-004's "no package installs" boundary, for this isolated scope only.

## 4. Not Approved

No WP-002 stage exit, package or gate closure, independent audit, verification of DEV-003, material residual-risk acceptance, release, publication, hosted CI, system-wide installation or Windows supported-platform claim follows from APR-005.
