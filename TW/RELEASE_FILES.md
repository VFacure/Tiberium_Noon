# TW release files

A Tiberium Noon release carries the files of both editions. The TW edition contributes exactly these, from
`build/` after `Rebuild_Tiberium_Noon.py` and a passing `tools/verify_merge.py`:

| Release asset name | Built file | Version 1.0.1 sha256 | Bytes |
|---|---|---|---|
| `Tiberium_Noon_TW.big` (whole, joined) | `build/Tiberium_Noon.big` | `0efbdc2e21fb1532f7b79aa2475256b5f2c0e30bbb838c2e08baa72dd4489a2f` | 3,032,130,617 |
| `Tiberium_Noon_TW.big.part001` | part 1 of `build/Tiberium_Noon.big` | `a92e79ecfbc4b200d44e50e4673f8d6b83a026352246def3cf827479f0b82985` | 2,000,000,000 |
| `Tiberium_Noon_TW.big.part002` | part 2 of `build/Tiberium_Noon.big` | `41b1053b109f09c72704b7cf92689435ed397b13d0e9d0eac3f62eb7748acb1d` | 1,032,130,617 |
| `Tiberium_Noon_TW.skudef` | `build/Tiberium_Noon.skudef` | `50e21b2ec035d9f9c96d50f6b8790bfe4b831f909fe92e1b59a86c476fd33567` | 41 |

`python tools/split_release.py` writes these files to `build/release/` with their `SHA256SUMS` and proves that the parts, joined in order, give back the archive's hash and size (`reports/release-<version>.json`).

The `_TW` suffix only keeps the release assets of the two editions apart. **Installed, they must be named
`Tiberium_Noon.big` and `Tiberium_Noon.skudef`** (the skudef names `Tiberium_Noon.big`), in
`Documents\Command & Conquer 3 Tiberium Wars\Mods\Tiberium_Noon\`.

The release's single `SHA256SUMS` lists the lines above under their release asset names (`build/release/SHA256SUMS` is the TW part of it). `build/SHA256SUMS` holds
the same hashes under the built names.

GitHub limits a release asset to 2 GiB. The TW archive is larger, so it is uploaded split into numbered parts
(`Tiberium_Noon_TW.big.part001`, `.part002`, 2,000,000,000 bytes each but the last, joined by plain concatenation in order: `copy /b Tiberium_Noon_TW.big.part001 + Tiberium_Noon_TW.big.part002 Tiberium_Noon.big` on Windows) with the hash of the whole file
in `SHA256SUMS`; the release notes say how to join them. Releases are published by the coordinator after the
owner's live test, never by a worker.
