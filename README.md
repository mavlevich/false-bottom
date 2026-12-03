# False Bottom

> Working title. Cinematic crime game experiment.

Pre-production. Collecting ideas; the first goal is a small linear scene to test lighting, mood and one tense encounter.

- Idea and principles: [docs/vision.md](docs/vision.md)
- Not decided yet: [docs/open-questions.md](docs/open-questions.md)
- Planned experiments: [docs/prototypes.md](docs/prototypes.md)
- Quality, measuring and optimization rules: [docs/quality.md](docs/quality.md)
- Blender scripts for the greybox: [blockout/README.md](blockout/README.md)
- Rules for AI agents: [AGENTS.md](AGENTS.md) (`CLAUDE.md` and `GEMINI.md` point to it)

## Unreal project

`unreal/FalseBottom/FalseBottom.uproject`, Unreal Engine 5.8 (measured on 5.8.4, see `docs/quality.md`). The project has no C++ yet. Content (about 135 MB) is in the repository through Git LFS: run `git lfs install` before cloning, or `git lfs pull` afterwards. The Epic template content in it is recorded in `docs/assets.md`.

Conventions (Epic's naming page for 5.8 calls its scheme a recommendation, so these are ours):
- Own content lives under `Content/FalseBottom/`. Create subfolders (`Maps`, `Environments`, `Characters`, `Sequences`) when something goes into them.
- Names follow `Prefix_AssetName_Descriptor_Variant`. Prefixes from Epic's table: `SM_` static mesh, `SK_` skeletal mesh, `M_` material, `MI_` material instance, `T_` texture, `BP_` blueprint, `ABP_` animation blueprint, `LS_` level sequence. Our own: `L_` for maps (Epic lists none). A number is for a real variant (`SM_Washer_02`), never `final` or `v2`: history is in git.
- Third party assets keep their original names.
- Move and rename assets in the editor, not in Finder, so references stay intact. Fix up redirectors afterwards.

## License

The code in `tools/` and `.github/workflows/` is MIT. Everything else of our own is not licensed for reuse. Details and scope: [LICENSE.md](LICENSE.md).

## Setup after cloning

Git hooks are not part of a clone, so install them once per machine (also needs `git lfs install`):

```bash
cp tools/git-hooks/commit-msg .git/hooks/commit-msg && chmod +x .git/hooks/commit-msg
```

The `commit-msg` hook strips AI attribution lines (`Co-Authored-By` and "Generated with" naming an AI tool) from commit messages.
