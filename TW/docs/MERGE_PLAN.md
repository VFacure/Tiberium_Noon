# Merge plan: two archives into one

Stage A of the fork (2026-11-19). Read only; written before the first build.

## What the game loaded before

The predecessor ran on two archives, started by a launcher equivalent to `docs/legacy/predecessor-two-archive.skudef`
(input names as they are now):

```
mod-game 1.9
add-big compile-112-064.big     <- the data build, listed first
add-big Firestorm_1.12.big      <- the Firestorm 1.12 base, listed second
```

The SAGE engine mounts each archive's entries into one virtual file system, looked up by path, case- and
separator-insensitively. A path held by only one archive comes from that archive. For a path held by both, the game
reads **the copy from the archive listed first**, here the data build.

Evidence that the first-listed copy wins, from data the owner has played:

- Both archives hold `data/mod.manifest`, `data/mod.bin` and the rest of the compiled data stream. The data build's
  stream (26,297 assets) carries every change the owner tested and accepted: the Nod War Factory in slot 4, the hidden
  AI dispatch button, the crawler roster, the round-6 balance. If the base's stream had won, none of them would have
  been visible.
- Both hold `data/mod.str`; the data build's copy holds the description tooltips of build 057, which the owner saw.
- The data build holds 43 campaign maps that replace the base's; its crawler providers appear in the missions.

So the rule is **first-listed wins**, and the merged archive must hold, for every path, the data build's entry when
it has one, otherwise the base's entry.

## Inventory of the two archives

| | Entries | Data bytes |
|---|---|---|
| `compile-112-064.big` (data build) | 2,566 | 2,044,612,249 B archive |
| `Firestorm_1.12.big` (base) | 4,975 | 2,176,939,782 B archive |
| Paths only in the data build | 2,357 | 616,396,275 |
| Paths only in the base | 4,766 | 1,003,812,008 |
| Paths in both, identical bytes | 3 | `data/mod.version`, `data/mod_l.version`, `data/ini/playertemplate.ini` |
| Paths in both, different bytes | 206 | the compiled data stream `data/mod.*` and `data/mod_l.*` (incl. `mod.str`), `data/scripts/scripts.lua`, `data/scripts/scriptevents.xml`, and 39 campaign map folders (`map_12.*` stream parts and the `.map`) |

No archive holds two spellings of one path. Only-in-base entries are the interface (`data/aptui`, 280 entries), the
base's own compiled streams for art, audio and maps (`data/mod/...`, 3,590), map data and metadata (`data/maps`,
`data/mapmetadata`), terrain art, shaders, map libraries and `data/ini` files.

## The merged archive

- Every entry of the data build, in its order: 2,566 entries.
- Then every entry of the base whose path the data build does not hold, in its order: 4,766 entries.
- The 209 shared base paths are left out; the game never read them.
- Total 7,332 entries, 3,048,724,739 bytes. One intended byte change: the version label in `data/mod.str`
  (`" Firestorm V1.12"` becomes `" Tiberium Noon V0.1.0"`, the text the main menu shows). `data/mod.str` is a
  plain text string table read at start; build 057 already replaced it alone without recompiling anything.

### Equivalence on paper

For any path *p* the game asks for:

- before: if the data build holds *p*, its entry; otherwise, if the base holds *p*, the base's entry; otherwise
  not found (the game's own archives answer);
- after: the merged archive holds *p* exactly when the data build or the base holds it, and its entry is the data
  build's when that holds *p*, otherwise the base's.

The two lookups return the same bytes for every *p*, except `data/mod.str` (the label). Paths neither archive held are
still answered by the game's own archives in both cases. Entry order inside a BIG has no meaning to the lookup. The
names are stored exactly as in their source archive. `tools/verify_merge.py` checks all of this entry by entry.

### Size limit

BIG4 offsets are 32-bit. The merged archive is 3.05 GB, under the 4 GiB limit. The base archive already served 58
entries the game uses (the compiled shaders and the map libraries) from offsets past 2 GiB, so the engine reads
offsets as unsigned. Entries past 3 GB are new territory for this engine; that is the one thing in the merge that only
the owner's live test can confirm (`docs/TESTING.md`).

### Disk

206 GB free before the build. The merged archive takes 3.05 GB; nothing of the predecessor was deleted.
