# TW cleanup plan, r9 (2026-11-16)

Keep: `compile-112-061` (deployed, SHA-256 b8865ba0...c479) and `compile-112-060` (rollback, b8cbcea9...67e3): their BIGs in `_Build\ai-candidates` and the `compile-112-060` / `compile-112-061` folders; sources, tools, reports, baselines, base, inputs, stock, decompiled, runtime-fixes, tracked files. Documents mod folder already holds only the current BIG, README, skudef and the base BIG (nothing to delete). `ai-candidates` already holds only 060 and 061. The Magi folder holds no TW logs.

Delete (nothing else):

| Path | Bytes |
|---|---:|
| `C:\Users\Vinicius Facure\Desktop\Projects\Tiberium_Noon\TW\_Build\compile-112-058` | 1213056007 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\tiberium-noon` | 448534509 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\SHA256SUMS-v1.12-r5.txt` | 189 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\SHA256SUMS-v1.12-r6.txt` | 189 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\tiberium-noon-v1.12-SHA256SUMS.txt` | 189 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publish_revision_112_r5.py` | 4929 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publish_revision_112_r6.py` | 4567 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publication-revision-112-r5.json` | 959 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\publication-revision-112-r6.json` | 996 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\preserved-releases-after-r5-source.json` | 1394 |
| `C:\Users\Vinicius Facure\Desktop\Projects\_GitHubPublishing\preserved-releases-after-r6.json` | 2673 |
| Total (logical) | 1661606601 |

Why: `compile-112-058` is a superseded build folder (git-ignored, no live build reads it; 060 and 061 build from the 060/061 folders). `_GitHubPublishing\tiberium-noon` is the retired TW staging mirror (PUBLISHING.md 2026-11-15 update); it holds hard links to canonical files, so it is removed by deleting only its own directory entries, after which the canonical files are re-verified. The r5/r6 sums, scripts and plans belong to releases deleted on 2026-11-15. GitHub: release v1.12-r7 and its tag are deleted (r9 is Latest, r8 is the rollback); an older 1.11 release and source-assets stay.
