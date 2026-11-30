# Release files (Kane's Wrath edition)

A Tiberium Noon release carries both editions. The KW edition contributes exactly these two files, renamed in the
release assets so they cannot be confused with the TW edition's files:

| File in `KW/` | Release asset name | What it is |
|---|---|---|
| `build/Tiberium_Noon.big` | `Tiberium_Noon_KW.big` | the whole mod: one BIG on stock KW 1.2 |
| `build/Tiberium_Noon.skudef` | `Tiberium_Noon_KW.skudef` | `mod-game 1.2` + `add-big Tiberium_Noon.big` |

The player installs them into `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\` under their original
names (`Tiberium_Noon.big`, `Tiberium_Noon.skudef`) and picks the mod in the KW mod launcher.

Their SHA-256 hashes go into the release's single `SHA256SUMS`. The current values are in `KW/STATUS.json`
(`current_build.sha256` and `current_build.skudef_sha256`); `build/SHA256SUMS` holds the same two lines (written by `tools/deploy_build.py`).

Nothing else from `KW/` goes into a release: no source, no tools, no third-party inputs.

Current (1.0, `compile-noon-016`, the first stable release). Release-named copies with this `SHA256SUMS` are in
`build/release/` (the BIG is 1,415,660,486 bytes, under 2 GiB, so it is not split):

| Release asset | Bytes | SHA-256 |
|---|---:|---|
| `Tiberium_Noon_KW.big` | 1,415,660,486 | `588ca01dc170981124253432b0e651cf2ce21e45a67c2fbc463724335d22fb12` |
| `Tiberium_Noon_KW.skudef` | 41 | `2d2c692991db8eb80c699c86c970ad8fa32570d4722fd7464293b3b474874cc8` |

```
588ca01dc170981124253432b0e651cf2ce21e45a67c2fbc463724335d22fb12  Tiberium_Noon_KW.big
2d2c692991db8eb80c699c86c970ad8fa32570d4722fd7464293b3b474874cc8  Tiberium_Noon_KW.skudef
```
