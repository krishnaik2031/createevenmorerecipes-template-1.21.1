# Workflow: planning, models, subagents, worktrees (full text)

Moved verbatim from CLAUDE.md, which keeps a short version of each rule. Read it when planning a big update or before spawning a subagent. The skills `/plan-update`, `/chat <plan>`, `/ask` and `/finish` (`.claude/skills/`) carry the procedure.

## Splitting big updates across sessions
When planning an update that looks pretty big (many features, several systems, or more than one session of work), recommend splitting it across multiple Claude chats/sessions, if it can be split: say where the cuts go (e.g. foundation blocks and gates, then content and tiers, then Ponder/JEI/lang/guide polish), and that each piece is committed and merged into `main` before the next starts. If it can't be split sensibly (shared core system, same shared files, recipes that only make sense together), say so and why instead.

**Default: sequential.** Run the pieces one chat after another, each merged into `main` before the next starts. Use parallel worktrees only when the user asks and the pieces share no systems, generator scripts or tag files (see Worktrees below).

**Size guide:** one system or theme per chat, about 4-6 features each. A 15-feature update is proposed as about 3 chats, for example 4 + 6 + 5, with the foundation blocks and gates in the first chat and Ponder/JEI/lang/guide polish spread over the others. Don't cut the feature count to fit; spread it over more chats.

**Model + effort per chat:** when proposing the plan, say for each chat which model and effort level to implement it with, and why in a few words (e.g. Sonnet low for recipe, lang and Ponder passes, single machines and several machines on an existing base; Sonnet medium for a new framework; Opus high for mixins against Create internals or cross-system work; measured in `guide/model-choice.md`, "Effort trial"). Planning itself stays on Sonnet.

## Models, subagents and worktrees
- **Planning:** Sonnet. Opus only for large cross-system updates, mixin design against Create internals, and final review of large merges.
- **Main agent by default** for bug fixes, single machines, tier variants, recipe/lang passes, Ponder and other small/medium work: each subagent re-pays CLAUDE.md, guide sections, sibling files, the brief and the review.
- **Large updates only: 2-4 subagents** (Agent tool with `model`), never one per block:
  - one `haiku` agent for bulk asset JSON (blockstates, models, loot, tags, lang) copied from named siblings with exact ids, and recipe JSON whose every value the brief lists; it runs `check_assets.py` (+ `./gradlew compileJava` if it touched Java). Never generated files, balance or mixins.
  - one or two `sonnet` agents for independent Java chunks (BEs, renderers, Flywheel visuals, JEI, Ponder) or generator scripts, briefed with the guide file, line ranges and the cross-system rules that apply.
  - The main agent keeps mixins, cross-system work and balance, and reviews results (build, `check_all.py`, client-log grep).
- **Worktrees:** one per larger multi-file feature branch (tell the user); create it with `git worktree add -q ../<name> -b <name>` (`-q` matters: the progress line is one `\r`-separated blob, `| tail` does not shorten it, and it cost ~1-2k tokens each time); small tasks on the current branch. A subagent gets its own worktree only when running in parallel with another editing agent; then each registers in its own holder/client class with one-line hooks in shared files and writes its lang keys as one contiguous block. Delete worktrees once merged.
- While subagents run, one status line when one finishes is enough.
- **When a task is finished** (build and checks pass): commit it, merge it into `main` (if it was on a branch or worktree), and delete the worktree and branch that are no longer needed. Only remove worktrees and branches you created; leave other tools' worktrees alone. The merge goes through `tools/finish_merge.sh <branch> "<message>"` (lock, sync check, `--no-ff` merge, push, cleanup): the main checkout is shared by all concurrent chats and must never sit in a half-finished merge (conflicts, re-checks and version bumps are done in the worktree; exit code 5 means `main` moved, so `git merge main` in the worktree and retry).
