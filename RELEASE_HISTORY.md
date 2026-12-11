# Release history

Releases that were replaced on GitHub. Each entry keeps the tag's commit, the asset hashes and the notes as published, so an old
release can be rebuilt from its commit and checked against these hashes.

## Tiberium Noon 1.0 (tag `v1.0`, published 2026-11-30, replaced by 1.0.2 on 2026-12-11)

Tag `v1.0` pointed at commit `2ffc13e8eecc9363077579481a29cc3cfabee356`. Editions: TW 1.0, KW 1.0.

| Asset | Bytes | SHA-256 |
|---|---:|---|
| `SHA256SUMS` | 544 | `c9822da165c6e145f493fb22d3be9ec7f5d951e2cc128381ab6c8ba672381f3b` |
| `Tiberium_Noon_KW.big` | 1,415,660,486 | `588ca01dc170981124253432b0e651cf2ce21e45a67c2fbc463724335d22fb12` |
| `Tiberium_Noon_KW.skudef` | 41 | `2d2c692991db8eb80c699c86c970ad8fa32570d4722fd7464293b3b474874cc8` |
| `Tiberium_Noon_TW.big.part001` | 2,000,000,000 | `0149f118d655adaf36ef34dd9d3807e5ce020128cce642cef382ee35d27efe5f` |
| `Tiberium_Noon_TW.big.part002` | 1,032,128,459 | `b25d15a85985346082288ab6f039d3bec40326093136562dcbaa8c67a2b0cbfd` |
| `Tiberium_Noon_TW.skudef` | 41 | `50e21b2ec035d9f9c96d50f6b8790bfe4b831f909fe92e1b59a86c476fd33567` |

<details><summary>Release notes as published</summary>

# Tiberium Noon 1.0: the first stable release

Firestorm and Tiberium Resonance, fused into one war for the Tiberium age. It comes in **two editions**: one for **Command & Conquer 3: Tiberium Wars** and one for **Kane's Wrath**.

## Downloads

| Edition | Files |
|---|---|
| **Kane's Wrath** (patch 1.02) | `Tiberium_Noon_KW.big`, `Tiberium_Noon_KW.skudef` |
| **Tiberium Wars** (patch 1.09) | `Tiberium_Noon_TW.big.part001`, `Tiberium_Noon_TW.big.part002`, `Tiberium_Noon_TW.skudef` |

## Install

**Kane's Wrath**
1. Create `Documents\Command & Conquer 3 Kane's Wrath\Mods\Tiberium_Noon\`.
2. Put the two KW files in it and rename them to `Tiberium_Noon.big` and `Tiberium_Noon.skudef`.
3. Start Kane's Wrath, open **Game Browser â†’ Mods**, pick Tiberium Noon and play.

**Tiberium Wars**
1. Create `Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon\`.
2. The TW archive is over GitHub's 2 GB file limit, so it ships in two parts. Join them inside that folder:
   - Windows command prompt: `copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big`
   - PowerShell: `cmd /c copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big`
   Then delete the two part files.
3. Rename `Tiberium_Noon_TW.skudef` to `Tiberium_Noon.skudef`.
4. Start Tiberium Wars, open the mod launcher, pick Tiberium Noon and play.

To check your download, compare it with `SHA256SUMS` (the `Tiberium_Noon_TW.big` line is the joined file).

## Credits

Built on the work of the **Firestorm** team and the **Tiberium Resonance** authors. Command & Conquer 3 and its assets belong to Electronic Arts and are used under EA's modding allowance. This is a free, non-commercial fan project.

</details>
