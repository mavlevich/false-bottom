# Quality

Short working rules. Check Unreal tooling details against the official documentation of the chosen engine version.

## Visual experiments

For each experiment record:
- references and the qualities to check: contrast, color, face readability, depth of space;
- saved cameras and a short route through the scene;
- resolution, graphics settings and how the image was captured;
- known defects.

Judge stills and playthroughs separately. In motion check: shadow flicker, exposure jumps, reflections, geometry intersections, texture scale, camera behavior.

Completion condition for the first experiment: a few consistent frames and a short controlled walkthrough that keeps the intended atmosphere.

## Performance

Measurements must be reproducible:
- the same scene, route, resolution and settings when comparing;
- machine, OS, engine version and build configuration are stated;
- measure frame time, CPU and GPU time, P95 and P99, memory, visible hitches;
- first run and warmed-up pass are recorded separately;
- a performance change is weighed against any change in image quality.

Use a packaged Development build for conclusions. Keep editor measurements as a separate category.

Reference points: 60 FPS is about 16.7 ms per frame, 30 FPS about 33.3 ms. The real budget for a specific Mac is decided after the first measurement.

## Dead code

- Remove unused imports, variables, functions, unreachable branches and commented-out implementations.
- After an experiment, remove stubs and debug output.
- Look for duplication and leftovers of a previous approach.
- Before deleting, account for calls from Blueprints, configs and dynamic references: no direct C++ call does not prove the code is unused.
- After deleting, rerun the relevant checks.

## Optimization

1. Find the problem and a reproducible scenario.
2. Measure the starting state.
3. Find the cause: CPU, GPU, memory or resource loading.
4. Make a limited change.
5. Measure again, then check correctness and the image.

During self-review watch for unneeded Tick, repeated object lookups, allocations in hot paths, extra loads and excessive logging. Fix them against a real scenario: caching also adds bugs.

## Tooling

Added together with the matching code, not earlier. Status: only the repository checks in `tools/check-docs.sh` and their regression tests in `tools/tests/run.sh` are set up (CI runs both through `.github/workflows/docs-check.yml`). Everything else in the table is not configured yet.

| Area | Checks |
|---|---|
| C++ | clang-format, compiler warnings, Unreal Build Tool static analysis, clang-tidy |
| Blueprints | compile affected Blueprints, errors and warnings |
| Assets | Unreal Data Validation with project rules |
| Python | ruff check, ruff format --check |
| Docs and repo | `tools/check-docs.sh`: long dashes, Cyrillic, trailing spaces and tabs, final newline, Markdown links (needs python3), valid LFS pointers, files over 10 MB outside LFS, AI attribution in PR commit messages. `--staged` checks the exact index content, `--worktree` also covers untracked files, no flag runs both |

The same checks run locally and in CI with pinned tool versions. CI is added together with the Unreal project and a remote repository. Windows and macOS are checked separately: a pass on one platform does not confirm the other.

CI notes for a public repository (verify current GitHub terms):
- Standard hosted runners are free for public repos, with limits on run time and concurrency. Larger runners are paid.
- Git LFS storage and bandwidth are billed separately from Actions minutes, and CI downloads count. Lightweight checks must not fetch LFS or game assets.
- Do not attach a personal machine as a self-hosted runner for a public repo: code from external pull requests could run on it. Run full builds locally first.
- Whether Unreal builds fit a hosted runner depends on project size and resources. Test it when the project exists, do not assume either way.
