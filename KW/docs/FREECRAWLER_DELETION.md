# Deletion plan: `Projects/Resonance_FreeCrawler` (owner order 4)

The owner confirmed that the whole folder is to be deleted permanently once deleting it is proven safe. The KW maintainer ran the
safety check on 2026-11-19.

## Safety check

| Condition | Result |
|---|---|
| (a) Nothing in Tiberium Noon reads it | KW never read it. The TW edition confirmed by message that its build reads only `TW/inputs/*.big`; the last TW references were dead one-shot scripts, now removed. A grep of `Projects/Tiberium_Noon` (excluding the git-ignored `KW/_archive`) for the folder name is empty. |
| (b) The four Resonance archives are duplicates | SHA-256 equal to the copies in `Projects/Tiberium Resonance Unpacked`: Income `c845739f…70bb`, Maps `ce03926d…087c8b`, Misc `05046d74…a4a5`, Streams `65b6ecea…4090`. None is hard-linked (one link each). |
| (c) Anything unique | Only that mod's own output, which the owner wants gone: `Resonance_FreeCrawler.big`, its skudef, README, `Install-FreeCrawler.ps1`, `Readme/` and `_FreeCrawlerBuild/`. Nothing in the Documents mod folders points at it. |

## What is deleted (the whole folder)

| Path | Files | Bytes |
|---|---|---|
| `Resonance_0.3.01BT_Streams.big` | 1 | 3,539,657,129 |
| `_FreeCrawlerBuild/` | 964 | 2,719,586,290 |
| `Resonance_FreeCrawler.big` | 1 | 613,032,268 |
| `Resonance_0.3.01BT_Income.big` | 1 | 504,669,025 |
| `Resonance_0.3.01BT_Maps.big` | 1 | 417,718,993 |
| `Resonance_0.3.01BT_Misc.big` | 1 | 1,961,476 |
| `Readme/` | 4 | 36,301 |
| `Install-FreeCrawler.ps1` | 1 | 2,387 |
| `README.md` | 1 | 1,495 |
| `Resonance_FreeCrawler.skudef` | 1 | 188 |
| **Total** | **976** | **7,796,665,552** |

## Log

2026-11-19, the KW maintainer: the game was not running. A recount of the folder matched the plan exactly (976 files,
7,796,665,552 bytes), and then the whole folder was deleted. The folder no longer exists. Drive C: free space rose by
7,798,644,736 bytes (allocation overhead included), to 214,982,295,552 bytes free.
