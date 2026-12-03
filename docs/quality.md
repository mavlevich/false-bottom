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

Reference points: 60 FPS is about 16.7 ms per frame, 30 FPS about 33.3 ms. The real budget is set on the M5 Pro and a Windows machine, not on the M1 (see `vision.md`, Engine).

### Editor baseline, 2026-12-03

MacBook Air M1 16 GB, macOS 15.7.4, Unreal 5.8.4, editor viewport (not a packaged build), Metal, no Nanite or Virtual Shadow Maps. Greybox slice (street, laundromat, passage, basement), one directional light and one skylight, no interior lights, no character. Output 2652x1768 px, internal render 1201x801 upscaled. A camera flies a 59.4 m route at 2 m/s for 30 s per pass; table shows the warmed-up pass, wall-clock frame time.

| Variant | Avg ms | P95 ms | P99 ms | Frames over 33 ms |
|---|---|---|---|---|
| Default (Lumen GI and reflections, TSR) | 57.8 | 63.0 | 66.0 | 512 of 514 |
| Same, repeated | 63.8 | 67.0 | 73.8 | 464 of 466 |
| TAA instead of TSR | 40.6 | 43.6 | 46.9 | 725 of 732 |
| Lumen off (no GI, SSR reflections), TSR | 37.2 | 39.2 | 41.3 | 789 of 799 |
| Lumen off, no anti-aliasing | 13.8 | 14.9 | 15.6 | 0 of 2155 |

Same route after adding 23 interior point lights (movable, shadows on), light flat materials and four test characters, warmed-up pass:

| Variant | Avg ms | P95 ms | P99 ms | Frames over 33 ms |
|---|---|---|---|---|
| Default (Lumen, TSR) | 94.7 | 105.2 | 106.5 | 314 of 314 |
| TAA instead of TSR | 66.2 | 75.9 | 79.0 | 449 of 449 |

Lights, materials and test characters together added 31 to 37 ms in the default configuration (94.7 against 63.8 or 57.8, beyond the 10% noise; the lights were not measured separately from the rest). Cheaper variants on the lit scene, warmed-up pass (the default run repeated with ProfileGPU gave 91.6 ms):

| Variant | Avg ms | P95 ms | Frames over 33 ms |
|---|---|---|---|
| 23 interior lights without shadows | 79.8 | 84.9 | 373 of 373 |
| Scalability sg.GlobalIllumination, Reflection, Shadow quality 1 | 52.7 | 57.9 | 564 of 564 |
| Lumen off (SSR), TSR | 57.7 | 65.2 | 515 of 515 |
| Lumen off, TAA | 33.2 | 40.8 | 464 of 895 |

Step cost along the build ladder (`prototypes.md`, P0), default settings, warmed-up pass, editor on the M1:

| Step | Avg ms | P95 ms | Note |
|---|---|---|---|
| Lit scene (23 interior lights) | 91.6 and 94.7 | 102.0 and 105.2 | two runs |
| Plus wet street (puddle material, 3 street lights) | 95.1 and 96.5 | 110.0 and 110.8 | two runs, 2 to 5 ms above the lit scene, inside the 10% noise |
| Plus haze (exponential height fog, volumetric, density 0.15) | 123.8 and 96.2 | 169.4 and 105.0 | warmed-up passes of two runs. The first passes read 96.4 and 95.3 (P95 105.4 and 104.3). The 123.8 ms pass was not reproduced and its cause is not found, so the cost of haze is not established reliably |
| Plus post process (bloom, vignette, fringe, grade) | not measured reliably | | the machine was under load (an orphaned Wine process at 100% of one core, Firefox and the Storage settings open, load average above 20): the control runs with all four effects switched off read 129 to 132 ms, slower than the runs with them on (110 to 126 ms). Repeat on a quiet machine |

ProfileGPU on the lit scene shows TSR at about 26 ms, many separate point light shadow passes (1 to 2 ms each) and Lumen probe passes of 13 to 20 ms. Pass names on Metal moved between two camera points (the big Lumen line differed), so read these as rough attribution only. The editor output is 2652x1768 px with an internal render of 1201x801 (about 0.96 million pixels); native 1080p is 2.07 million. TSR cost depends on both the internal and the output resolution, so the output size alone does not predict a packaged 1080p build, and the transfer is not measured.

Two identical runs differ by about 10%, so smaller differences are noise. The scene is GPU bound (CPU game thread about 5 ms). These are differences between whole configurations, not the cost of one technology. Replacing TSR with TAA cut the frame time by 17 to 23 ms on the empty slice and 28 ms on the lit one (TAA still costs time). Switching off Lumen cut it by 21 to 27 ms on the empty slice and 37 ms on the lit one, but that also swaps Lumen reflections for SSR. Each difference comes from separate runs, so each carries the 10% noise. `r.ScreenPercentage` has no effect in the editor viewport. Peak process memory in the first run was 3.1 GB. Not yet measured: packaged build, a game-sized resolution, memory in a packaged build, the same on M5 Pro.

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
