# Cleanup plan, TW v1.12-r10 (2026-11-17)

Kept: `ai-candidates/compile-112-062.big` (current, b919191f...c83d) and `compile-112-061.big` (rollback, b8865ba0...c479); `compile-112-062/release-root` and `mod_crawler*` (compile output of the current build); `compile-112-061/release-root` (needed by `verify_nodpp_062.py`); `inputs`, `source`, `stock`, `baseline`, `tools`, `decompiled`, the two "Unpacked" folders and all reports.

To delete (sizes in bytes, measured 2026-11-17):

| Path (under `Tiberium_Noon/TW/_Build`) | Size | Why |
|---|---:|---|
| `compile-112-062/oldsrc` | 1,792,936,685 | control compile and its source copy, used once by the 062 merge |
| `compile-112-062/verify-extract` | 464,453,443 | extraction of the 062 BIG, reproducible from it |
| `compile-112-062/run_old.ps1` | 538 | launcher of the control compile |
| `compile-112-061/mod_crawler` | 603,144,518 | compile output of the superseded build |
| `compile-112-061/mod_crawler.bin`, `.imp`, `.manifest`, `.relo` | 133,550,572 + 136,276 + 3,715,828 + 2,305,748 | same |
| `compile-112-061/stringhashes.bin`, `.imp`, `.manifest`, `.relo` | 979,284 + 4 + 140 + 101,980 | same |
| `compile-112-061/verify-extract` | 464,540,478 | extraction of the 061 BIG |
| `compile-112-058-main.log`, `compile-112-062-main.log` | 1,225 + 1,044 | compile logs of superseded builds |
| `tools/temp2` | 0 | temp dir of the control compile |
