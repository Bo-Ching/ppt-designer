# PPTX Designer v0.3 — 實測報告
測試日期：2026-12-17（Asia/Taipei）。這是本次套件實際執行結果，不是預期測試計畫。

## 環境
Linux；Node 24.24.0，Python 3.12.16，PptxGenJS 4.0.1，python-pptx 1.0.2，Pillow 13.0.0，PyMuPDF 1.26.6，jsonschema 4.26.0，LibreOfficeDev 26.8.0.0.alpha0（soffice）。
原始主題設計字體 Microsoft JhengHei、Consolas 未安裝，fc-match 分別回傳 OpenAI Sans、DejaVu Sans Mono；因此測試環境可能有字型替代、程式碼字距差異。繁中測試頁目視可讀。正式使用應安裝合法原始字型後重新渲染與審查。

## 自動測試
| 測試 | 結果 |
|---|---|
| npm test：v0.2 demo 兩主題生成及 PPTX lint，每份 5 頁 | PASS |
| 原 smoke：刻意超出頁面、錯誤比例 | PASS（已拒絕） |
| 原 plan 回歸 1 正向、4 負向 | PASS |
| 新 schema/semantics：8 份正向 plans、14 種負向 plans | PASS |
| 單頁 ID 渲染，未知 ID 拒絕 | PASS |
| 無效 plan build / 未建立的版本 publish | PASS（已拒絕） |
| test_gate.py：缺 review、漏頁、錯 hash、無效警告處置、PPTX 竄改、缺 preview、policy mismatch | PASS（7 種均拒絕） |
| v0.2 demo 完整 build，5 頁 | PASS（未發布；僅回歸測試） |
| 4 份 v0.3 測試簡報的完整 publish | PASS |

14 個新負向計畫：未知欄位、themeOverrides、region 重疊、未核准元件、Strict 使用元件格線、模式升級、Adaptive 使用絕對位置、表格欄位數不符、圖表資料數不符、重複 ID、過小 KPI、錯誤比例、未核准色碼、小於 schema 最小字級。測試程式見 tests/。

## 交付範例（共 8 頁）
| examples/generated 子目錄 | mode | theme | 頁數 | lint errors / warnings | content errors | visual review | publish |
|---|---|---|---:|---|---|---|---|
| technical-learning-enterprise | adaptive | technical-learning | 3 | 0 / 0 | 0 | PASS* | PASS |
| corporate-report-enterprise | adaptive | corporate-report | 3 | 0 / 0 | 0 | PASS* | PASS |
| custom-single | custom | corporate-report | 1 | 0 / 0 | 0 | PASS* | PASS |
| strict-single | strict | corporate-report | 1 | 0 / 0 | 0 | PASS* | PASS |

* 所有八張預覽已逐頁目視，未發現遮擋或裁切；前兩份測試程式碼區的替代字型字距不完全一致。這些樣本為基本版型功能驗證，非高密度企業簡報壓力測試。相同內容以兩主題生成以比較固定設計系統。Adaptive 的三頁包含全部八種元件與原生 table/chart；Custom 測絕對座標；Strict 測繁體中文兩欄版型。原始 v0.2 兩套 theme JSON 與附帶 reference decks 均維持原檔。

每個 generated 範例目錄含 deck.pptx、plan.json、qa.json、content-qa.json、manifest.json、review.json、各頁 PNG 及 contact sheet，可追溯發布依據。manifest 的 awaiting-review 是當時 build 狀態，核准證據見 review.json；成功 publish 已複製該版本及 review。
重跑：npm test；python scripts/build.py examples/technical-learning-enterprise.json ./work；python tests/test_gate.py ./work/builds/v001（僅用已完整生成的 build）。
測試原始輸出節錄在 tests/results/。發現的負向例是預期拒絕，非執行失敗。

## 尚未驗證 / 未實作
- PowerPoint Windows/macOS 實際開啟與投影、完整不同字型及不同 LibreOffice 版本測試。
- 未對所有 legacy layout、所有 chart variants、密集長文、複雜表格與大量長篇 deck 做完整視覺/壓力測試。
- 不同模式並非權限隔離；可寫入 policy/manifest 的 Agent 仍可能繞過 gate。未加入簽章、遠端強制策略和不可改稽核。
- Lint 的碰撞、文字尺寸、線段是估算；不涵蓋全部 chart XML、繼承樣式、旋轉群組與實際渲染問題。內容檢查是文字/數字存在性，非事實查核。
- 無獨立視覺判分與自動重試修復服務；由 Agent 當次審查。無並行子代理、二進位增量 patch、圖像資產管理、任意母片匯入。
- 未執行完整 transitive SBOM、安全漏洞掃描或企業法律審核。PyMuPDF 需注意授權。
