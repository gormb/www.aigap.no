# LddWasm Tracker

- Companion spec: `LddWasm.yaml`
- Repo root: `www.aigap.no`
- Goal: One cached Wasm runtime + parameterized scene/audio presets via the existing iframe reader, one VS Code prompt at a time.
- Current state: Audit `b/LifeDemandedDeath/Wasm` and `b/LifeDemandedDeath/_m/proto` before changing build/cache behavior.

## Design Axioms
- **Brownfield First (Reuse Before Invention):** Existing working seams (`Wasm/`, service workers, manifests, iframe bridges, audio players) are the default substrate; new abstractions are justified only by a concrete failure in the current seam.
- **Separation of Concerns (Engine vs. State vs. Narrative):** Keep the compiled runtime, per-scene parameters, audio transport, and prose/tracker in distinct layers with explicit contracts—so fixes happen once and content evolves without surgery.
- **Single Source of Truth (Derived, Not Duplicated):** Authoritative schemas, paths, and invariants exist in one canonical place; docs and trackers reference or summarize them rather than re-declaring competing copies.
- **Reversibility & Blast-Radius Containment:** Prefer small, composable, verifiable increments with clear reset/rollback boundaries so any wrong turn is cheap to undo without collateral damage.
- **Explicit Epistemics (Facts Over Guesses):** Distinguish verified repo facts from assumptions and unknowns up front, turning unverified details into explicit inputs or checks rather than silent defaults.

## Log
- 2026-12-28,16:01: Started `LddWasm.md` + `LddWasm.yaml` tracker; rooted paths at `www.aigap.no`; added Design Axioms.
