# False Bottom (working title)

Cinematic crime game experiment, US noir atmosphere (era: working assumption around 1990).
Solo developer working with AI agents. Status: pre-production, collecting ideas and running small experiments.

Current goal: a small lighting and scene experiment (`docs/prototypes.md`, P0 and P1). Gameplay ideas are hypotheses to test later, not a specification.

## Context to read first

- `docs/vision.md`: working hypotheses, what is deliberately out of scope, design principles. Hypotheses to test, not requirements.
- `docs/open-questions.md`: decisions not made yet. Do not treat them as decided.
- `docs/prototypes.md`: planned experiments with success criteria.
- `docs/quality.md`: visual checks, performance measuring protocol, dead code and optimization rules.
- `docs/assets.md`: source and license of every third-party asset.

## Rules

- Scope control: one small, finished thing beats many started things. Do not add systems, features or infrastructure that the current prototype does not need.
- Prototype first: a mechanic is not accepted until it has been played. Paper ideas are hypotheses.
- Do not build a custom system where a ready one is good enough (engine feature, plugin, library). If you propose custom work, say why the ready option fails.
- Verify technical facts (engine versions, platform support, feature maturity: production / beta / experimental) against official docs. Say when something is from memory and unverified.
- Never invent performance numbers. Measure (CPU/GPU frame time, P95/P99, memory) and report what was measured, on which machine.
- Performance is an architecture requirement. Primary targets: Windows x86-64 and macOS Apple Silicon. Development starts on MacBook Air M1 16 GB; heavy work moves to MacBook Pro M5 Pro 48 GB.
- Ask before: adding a dependency, adding a file over 10 MB, changing the engine version, or restructuring the repo.
- Rights: this repo is meant to be public. Before adding any third-party asset, code, music, font or AI-generated content, confirm its license allows use in a shipped game and redistribution in the repo. Only material with confirmed redistribution rights goes into git. Restricted material (for example Fab content) stays outside git, and its package name, version and acquisition steps are recorded in `docs/assets.md`. If unsure, do not add it and ask.
- Large binaries go through Git LFS only (see `.gitattributes`). Do not commit unless asked.
- Git workflow: work on a branch. Review happens on the local branch. Do not push or open a pull request until the review is done, its findings are fixed, and the reviewer has re-checked the fixes locally. A fix round does not end with a push: hand the local branch back for another review. Fix findings by amending or squashing into logical commits, not a trail of "fix review" commits. Keep the history short and meaningful.
- Keep docs short. When a decision changes, update the existing doc instead of adding a new one. Do not duplicate content across files.

## Definition of done

Before finishing a task: reread your own changes in full, including new files. Run the applicable checks (formatting, static analysis, build, behavior). Look for dead code, duplication and obvious wasted cost. Fix what you find. Do not disable a check to get a green result; an exception needs a concrete reason. Confirm an optimization with comparable measurements. In the report, list the checks you ran and state plainly what was not verified. A self-review is not an independent review. Stage your changes and run `tools/check-docs.sh` before every commit (it checks both the staged content and the working tree). Details: `docs/quality.md`.

## Style

- Talk to the owner in Russian in chat. Everything written into the repo is in English: code, code comments, commit messages, docs and file names.
- Do not use long dashes (em dash) in any text. Use commas, colons or periods.
- Write concretely. No promotional wording, no boilerplate intros.
- Comments explain reasons and constraints, not what the code obviously does.
- No stubs, placeholder TODOs, speculative wrappers or docs without a current need.
- Do not claim "production-ready", "optimized" or "fully tested" without evidence.
- No AI attribution anywhere: no `Co-Authored-By` trailer and no "Generated with ..." lines in commits, pull requests, code or docs. This is an owner decision. Required third-party license attributions stay.
- Be direct. If an idea is weak, say so and propose an alternative.
