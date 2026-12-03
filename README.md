# False Bottom

> Working title. Cinematic crime game experiment.

Pre-production. Collecting ideas; the first goal is a small linear scene to test lighting, mood and one tense encounter.

- Idea and principles: [docs/vision.md](docs/vision.md)
- Not decided yet: [docs/open-questions.md](docs/open-questions.md)
- Planned experiments: [docs/prototypes.md](docs/prototypes.md)
- Quality, measuring and optimization rules: [docs/quality.md](docs/quality.md)
- Blender scripts for the greybox: [blockout/README.md](blockout/README.md)
- Rules for AI agents: [AGENTS.md](AGENTS.md) (`CLAUDE.md` and `GEMINI.md` point to it)

## License

The code in `tools/` and `.github/workflows/` is MIT. Everything else of our own is not licensed for reuse. Details and scope: [LICENSE.md](LICENSE.md).

## Setup after cloning

Git hooks are not part of a clone, so install them once per machine (also needs `git lfs install`):

```bash
cp tools/git-hooks/commit-msg .git/hooks/commit-msg && chmod +x .git/hooks/commit-msg
```

The `commit-msg` hook strips AI attribution lines (`Co-Authored-By` and "Generated with" naming an AI tool) from commit messages.
