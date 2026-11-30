# TW release files

A Tiberium Noon release carries the files of both editions. The TW edition contributes exactly these, from
`build/` after `Rebuild_Tiberium_Noon.py` and a passing `tools/verify_merge.py`:

| Release asset name | Built file | Version 1.0 sha256 | Bytes |
|---|---|---|---|
| `Tiberium_Noon_TW.big` (whole, joined) | `build/Tiberium_Noon.big` | `645ffe6d7983be8614c029cfcbfa349addb0f671adad11edd836f2c7f97f8643` | 3,032,128,459 |
| `Tiberium_Noon_TW.big.part001` | part 1 of `build/Tiberium_Noon.big` | `0149f118d655adaf36ef34dd9d3807e5ce020128cce642cef382ee35d27efe5f` | 2,000,000,000 |
| `Tiberium_Noon_TW.big.part002` | part 2 of `build/Tiberium_Noon.big` | `b25d15a85985346082288ab6f039d3bec40326093136562dcbaa8c67a2b0cbfd` | 1,032,128,459 |
| `Tiberium_Noon_TW.skudef` | `build/Tiberium_Noon.skudef` | `50e21b2ec035d9f9c96d50f6b8790bfe4b831f909fe92e1b59a86c476fd33567` | 41 |

`python tools/split_release.py` writes these files to `build/release/` with their `SHA256SUMS` and proves that the parts, joined in order, give back the archive's hash and size (`reports/release-1.0.json`).

The `_TW` suffix only keeps the release assets of the two editions apart. **Installed, they must be named
`Tiberium_Noon.big` and `Tiberium_Noon.skudef`** (the skudef names `Tiberium_Noon.big`), in
`Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon\`.

The release's single `SHA256SUMS` lists the lines above under their release asset names (`build/release/SHA256SUMS` is the TW part of it). `build/SHA256SUMS` holds
the same hashes under the built names.

GitHub limits a release asset to 2 GiB. The TW archive is larger, so it is uploaded split into numbered parts
(`Tiberium_Noon_TW.big.part001`, `.part002`, 2,000,000,000 bytes each but the last, joined by plain concatenation in order: `copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big` on Windows) with the hash of the whole file
in `SHA256SUMS`; the release notes say how to join them. Releases are published by the coordinator after the
owner's live test, never by a worker.
