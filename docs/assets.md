# Third-party assets

Check rights before adding an asset, then record it here. Check the license on the source page, it can change.

## Before adding

- The license must allow use in a shipped game. If the repository may become public, it must also allow redistributing the source files.
- Music, fonts, audio samples and code each have their own license terms. Do not assume they follow the license of the pack they came from.
- Copied or adapted code must have a license compatible with the project.
- AI-generated content: record the tool and check its terms of use.
- MakeHuman and MPFB: core assets and the output are CC0 (`LICENSE.md`, section D, in the MPFB repository). Third party clothes, hair and textures added by the user keep their own license.
- Epic content: the Unreal Engine EULA version read on 1 December 2026 (an Epic PDF dated May 2023, not confirmed as current for 5.8) allows distributing Examples, defined as the Samples and Templates folders, including modified. Starter Content is defined as excluding Examples. After installing, record the install path of each Epic file used (mannequin, animations) before deciding whether it may go into git. Marketplace and Fab content is separate and stays outside git.
- If rights are unclear, do not add the asset. Ask the owner.

## Where things live

- In git: own work, plus third-party material whose license confirms redistribution.
- Look references (film stills, photos, mood boards) are for private study only. Keep them in `references/` at the repo root, which is ignored by git. Never commit them and never copy them into a game asset.
- Outside git (local or an allowed private storage): material that may be used in the game but not redistributed, for example some marketplace content. List it in the second table below with a way to obtain and import it.

## Register (in git)

| File or folder | Source (link) | License | Allowed in shipped game | Source redistribution allowed | Attribution required | Checked on |
|---|---|---|---|---|---|---|
| | | | | | | |

## Restricted assets (not in git)

| Package | Source (link) | Version | License | How to obtain and import |
|---|---|---|---|---|
| | | | | |
