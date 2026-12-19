# Workflow for Gemini: models, subagents, workspaces (full text)

Moved verbatim from GEMINI.md, which keeps a short version. Read it before spawning a subagent. The Claude equivalent is `guide/workflow.md`.

## Models, subagents and workspaces
- **Planning:** Hydrogen. Neon only for large cross-system updates, mixin design against Create internals, and final review of large merges.
- **Main agent by default** for bug fixes, single machines, tier variants, recipe/lang passes, Ponder and other small/medium work: each subagent re-pays `GEMINI.md`, guide sections, sibling files, the brief and the review.
- **Large updates only: 2-4 subagents** (`invoke_subagent` with `Model`), never one per block:
  - one Hydrogen (`inherit`) subagent for bulk asset JSON (blockstates, models, loot, tags, lang) copied from named siblings with exact ids, and recipe JSON whose every value the brief lists; it runs `python3 tools/check_all.py` (+ `./gradlew compileJava` if it touched Java). Never generated files, balance or mixins.
  - one or two `inherit` (Hydrogen) subagents for independent Java chunks (BEs, renderers, Flywheel visuals, JEI, Ponder) or generator scripts, briefed with the guide file, line ranges and the cross-system rules that apply.
  - The main agent (Hydrogen or Neon) keeps mixins, cross-system work and balance, and reviews results (`./gradlew build`, `python3 tools/check_all.py`, `python3 tools/check_log.py`).
- **Workspaces / worktrees:** one per larger multi-file feature branch (tell the user); small tasks on the current branch. A subagent gets an isolated workspace (`Workspace: "branch"` or `"share"`) only when running in parallel with another editing agent; then each registers in its own holder/client class with one-line hooks in shared files and writes its lang keys as one contiguous block. Clean up/delete branches once merged.
- While subagents run, one status line when one finishes is enough.
