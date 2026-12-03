# Third-party assets

Check rights before adding an asset, then record it here. Check the license on the source page, it can change.

## Before adding

- The license must allow use in a shipped game. If the repository may become public, it must also allow redistributing the source files.
- Music, fonts, audio samples and code each have their own license terms. Do not assume they follow the license of the pack they came from.
- Copied or adapted code must have a license compatible with the project.
- AI-generated content: record the tool and check its terms of use.
- MakeHuman and MPFB: core assets and the output are CC0 (`LICENSE.md`, section D, in the MPFB repository). Third party clothes, hair and textures added by the user keep their own license.
- Epic content: the Unreal Engine EULA web page (read on 3 December 2026, the page shows no date; an earlier read of an Epic PDF dated May 2023 agreed) lets us distribute Examples, defined as the Samples and Templates folders of the install, in source or object code to any third party, including modified (Section 5(b)). Starter Content (everything else installed, excluding Examples) has no such permission, so it stays out of git. The Epic Content License Agreement (Fab, Marketplace, Megascans) forbids source redistribution to third parties (Section 4), so that content stays outside git too.
- If rights are unclear, do not add the asset. Ask the owner.

## Where things live

- In git: own work, plus third-party material whose license confirms redistribution.
- Look references (film stills, photos, mood boards) are for private study only. Keep them in `references/` at the repo root, which is ignored by git. Never commit them and never copy them into a game asset.
- Outside git (local or an allowed private storage): material that may be used in the game but not redistributed, for example some marketplace content. List it in the second table below with a way to obtain and import it.

## Register (in git)

| File or folder | Source (link) | License | Allowed in shipped game | Source redistribution allowed | Attribution required | Checked on |
|---|---|---|---|---|---|---|
| `unreal/FalseBottom/Content/ThirdPerson`, `Input`, `LevelPrototyping`, `Characters/Mannequins`, `__ExternalActors__/ThirdPerson`, `__ExternalObjects__/ThirdPerson` | Unreal Engine 5.8 install, `Templates/TP_ThirdPersonBP/Content` and `Templates/TemplateResources/High/{Input,Characters,LevelPrototyping}`; every file compared byte for byte | Unreal Engine EULA, Section 5(b), Examples (unrealengine.com/eula/unreal) | Yes, as part of a product under the EULA (royalty terms apply) | Yes (Examples) | Not stated in the EULA text read | 2026-12-03 |
| `unreal/FalseBottom/Content/FalseBottom/Characters/MPFB` | MPFB Blender extension through `blockout/make_character_mpfb.py` | CC0 (MPFB `LICENSE.md`, section D) | Yes | Yes | No | 2026-12-01 |

## Restricted assets (not in git)

| Package | Source (link) | Version | License | How to obtain and import |
|---|---|---|---|---|
| | | | | |
