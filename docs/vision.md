# Vision

Working title: False Bottom. Status: working hypotheses, not requirements. Alternatives are open and nothing has been tested in play.

## Core (hypothesis)

The player controls a dangerous situation by reading people. They arrive with a job, find out who wants what and who knows what, pick an approach, act, and keep deciding whether to continue, change the method or walk away.

Main verb: read people and manage tension in a room.
Second verb: the car as a stage (the drive, conversation, surveillance, being tailed).

A shootout is a rare finale, not the norm. A quiet outcome must count as a full win.

## Episode structure

1. The drive: conversation, surveillance, observation. Facts are collected here.
2. The place: a scene with 3-6 NPCs who have different interests.
3. The turn: leave, or a short dangerous clash.
4. The drive away, with consequences that carry the story forward.

Target length of the first complete episode: 10-20 minutes.

## Actions for the first test

Starting guess, only three: talk, slip into the staff area unnoticed, leave. Threats and shooting come in a second stage, once the scene is interesting without them.

## Combat model (hypothesis)

- Hit zones instead of a single HP pool. Armor works per zone and per caliber.
- Wounds affect actions (arm, leg, torso with bleeding). No regeneration. Treatment is quick and limited.
- 1-3 serious hits take anyone out of the fight, the player included. The same rules apply to everyone.
- Little ammo, short magazines. Emptying a magazine is neither needed nor useful.
- Danger is readable in advance: tells before a shot, audible warnings. An unfair death counts as a design bug.
- Checkpoint before the scene, not before the shot. Being wounded continues the story.

## NPC AI (starting hypothesis)

- Instead of a single HP pool, NPC decisions are driven by parameters: Resolve, Fear, Stake (what they stand to lose), and a set of known facts.
- Simple utility AI or StateTree with 6-7 states: relaxed, alert, threatening, panicking, surrendering, fleeing, shooting.
- A hit sharply raises fear, so a fight often ends with a break in nerve, not with everyone dead.

## Narrative

- Starting guess: a list of 50-100 boolean facts about the world. Each NPC knows a subset. Lines and options unlock through facts.
- Consequences follow from signs the player could see, with no hidden punishment.
- 2-3 outcomes per scene are enough. No global reputation system.

## First location (hypothesis)

A Chinatown side street at night, with an ordinary laundromat among the shops (noodle house, pawn shop, herbal shop, grocery). The street reads as a real place: bilingual signs, vertical blade signs, strings of paper lanterns across the road, parked cars. Chinese text on signs is written or checked by a native speaker, not invented. A hidden club lies under the row of buildings. One street corner, the laundromat, a back door and stairs, a basement hall.
The player arrives by car and steps out at the curb. Outside: the rain has just stopped, wet asphalt, shop windows, one neon accent. In the laundromat: cold fluorescent light. In the basement: low ceiling, wood, worn armchairs, green felt under a local lamp, haze. It is comfortable, with a clear owner and regulars, and you know to watch your words.
Starting situation: collect a briefcase from a debtor. The owner wants no scandal, the debtor is afraid to come out, the guard wants the player to leave.

## Later idea

A detective line on the same location: the morning after an episode, the player investigates the place in one of 3-4 states that depend on the outcome. The facts the player created are now reconstructed from evidence.

Casino games the player can win or lose money at. Several casinos under different groups, richer or cheaper, built as dressing variants of the same location (light, props, crowd, stakes). Not tested, not planned before P2.

## Out of scope for the first version

Character switching, a police campaign, an open city, a Chinatown district beyond the first street, detailed team planning on a tablet, soft-body damage, Mass Entity crowds, simulating the whole world, a custom renderer.

## Principles

1. Atmosphere over scale. Cinematic feel over photorealism.
2. Danger is mutual, enemies value their lives.
3. Preparation is gameplay (reconnaissance), not management.
4. Do not build a custom system where a ready one fits.
5. An idea is accepted only after a playtest.
6. Every brand on screen is invented, in one shared universe of recurring fake brands (signs, packaging, cigarettes). No real brands, which also avoids rights problems. The brands are designed when a scene needs them.

## Engine

Unreal Engine 5.8 (latest stable at the time of the decision, released 17 June 2026), pinned by the owner. Do not change the version without the owner's decision.
Mac limits, from Epic's macOS requirements page (checked 1 December 2026): Lumen with software ray tracing needs M1 or newer. Nanite and Virtual Shadow Maps need M2 or newer and are in beta. Lumen hardware ray tracing and MegaLights need M2 or newer and are experimental. Minimum 16 GB, 32 GB recommended. The M1 development machine therefore works without Nanite and Virtual Shadow Maps. Xcode: minimum 26.0, recommended 26.1.1, 26.4 is not compatible. Windows rendering features are checked separately when a Windows machine is in use.

Rendering target (owner decision, 3 December 2026): the picture is cinematic, so Lumen, TSR and dynamic lights stay as the target quality. The M1 is a lower bound and a place to test ideas, not the quality bar; the budget is set on the M5 Pro and a Windows machine. The M1 editor baseline (`quality.md`) shows Lumen and TSR cost most of the frame there, so on the M1 use the cheaper settings only to keep iterating, and judge each new effect by its relative cost.

## Camera

Third person, the owner's working assumption (not yet played). A shoulder camera needs room, so play spaces keep a clear height of about 2.8 m or more and corridors about 1.6 m or more, with camera collision tuned in P0. Tighter places (stairs, the secret tunnel) are short and may use a closer camera. A first person view is not planned. These numbers are estimates, to be checked in the P0 walkthrough.

## Light and era

Working assumption: around 1990. The era is set by swappable packs: light setup, LUT, props, music. The architecture of the street, laundromat and basement stays neutral. Revolver, Heat and Ronin are visually close to this period. For the 70s, look for other references (The Godfather, The French Connection, Chinatown, Klute).

## References

Heat, Ronin, Revolver, Collateral, Taxi Driver, The Godfather, Chinatown, Hopper and Lynch for empty motels. Games: Hitman, Ready or Not, Night Call, Driver (1999), L.A. Noire.
