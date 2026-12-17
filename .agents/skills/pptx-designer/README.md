# PPTX Designer v0.3 — Enterprise Presentation Generation Skill

基於 v0.2 的可編輯 PowerPoint 生成技能，為企業內部技術分享、週報、專案報告設計。保留原始 technical-learning（藍灰與綠色重點）及 corporate-report（ICIC 紅黑灰）主題、原始參考簡報與舊版基礎版型。不必呼叫 LLM API；由現有 Coding Agent 準備受控 JSON。

## 安裝（建議 WSL / Linux）
需要 Node.js 18+、Python 3.10+、LibreOffice、fontconfig。使用合法來源的 Microsoft JhengHei / Consolas 字型（未附），避免渲染替代。
解壓縮後將整個 `pptx-designer` 目錄放在：
- Claude Code：專案 `.claude/skills/` 或 `~/.claude/skills/`
- OpenCode：專案 `.opencode/skills/` 或 `~/.config/opencode/skills/`

在 skill 目錄內執行：
```sh
npm install
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
npm test
```
請讓 Agent 使用同一個已安裝依賴的 Python（直接 node CLI 可設定 PPTX_PYTHON 為該 Python 路徑）。macOS 需要 LibreOffice 與 fc-match，Windows 請優先透過 WSL。依賴採版本範圍，企業部署前應固定 lockfile、掃描授權和漏洞。PyMuPDF 授權特別留意 THIRD_PARTY_NOTICES.md。

## 在 Agent 中使用
例如：「使用 pptx-designer skill、corporate-report 主題、strict 模式，依附件產生 5 頁專案進度簡報；完成 lint 與逐頁品質審核後交付 PPTX。」
如需要非固定組合，指定 adaptive；需要指定英吋座標，明確授權 custom。
不要讓 AI 直接產生任意 JS；AI 應僅輸出可驗證 plan，渲染器才建立 PPTX。

## 受控生成架構
```text
User + evidence -> Agent -> deck.json -> JSON Schema + semantic validation
  -> registered layouts / components -> render-slide.js -> native PPTX
  -> validate.py + content-qa.py -> LibreOffice previews -> review
  -> hash + revalidation -> published/vNNN/deck.pptx
```
- 固定 Design System：兩個原始 themes/*.json；16:9、固定 header/footer、色票、字體、留白與無陰影。
- Component Library：card、bullet-list、code-block、text、process-flow、kpi、table、chart（原生文字、形狀、圖表、表格）。
- 逐頁模組化：每頁穩定 ID、自己的 layout / components，可獨立生成一頁供開發預覽；正式交付仍全份重建。
- JSON Schema Draft 2020-12：欄位 allowlist、型態、元件種類；另檢查格線、邊界、配色、模式、資料形狀。

| Mode | Allowed | Prohibited |
|---|---|---|
| strict | 預設 layouts；固定 theme；每頁可選版型 | components、custom、columns、自訂卡片字級或填色 |
| adaptive（預設） | 舊版 layouts、核准元件在 12×12 格線上組合；受限卡片欄位 | 絕對座標、任意配色及 JS |
| custom | adaptive 能力 + 元件絕對座標 + 舊五種受限 elements | 任意 JS/OOXML、非核准配色/字體、越界 |

建議公司標準報告用 strict，技術解說用 adaptive；custom 是例外而非日常預設。模式欄位不是外部授權機制；Agent 必須遵守使用者的許可。

## CLI 與 Quality Gate
```sh
python scripts/build.py examples/technical-learning-enterprise.json ./work
# 檢閱 work/builds/v001/plan.json, qa.json, content-qa.json, preview/*
# 真正審查後才寫 review.json
python scripts/build.py examples/technical-learning-enterprise.json ./work \
  --publish ./work/builds/v001 --review review.json
```
review.json 範例（請用實際 manifest hash 與頁數）：
```json
{"hash":"REPLACE_WITH_DECK_SHA256","approved":true,"reviewedSlides":[1,2,3],"warningDisposition":{}}
```
有 warning 時，warningDisposition 的 key 是 qa.json issues 的零起算索引，value 為該警告的審查原因，如 `{"0":"背景容器與內容經目視確認無遮擋"}`。不得用空字串或跳過任何警告。應優先修正而非忽略。發布會重新確認 policy 和檔案雜湊、審閱頁數、警告處置、重新執行確定性檢查。不接受未完成的 build。每次 build 建新版本，不覆蓋舊版。若調整政策或內容，要重建再審查。

開發指令（無發布認證）：
```sh
python scripts/validate-plan.py examples/demo.json
node scripts/generate.js examples/technical-learning-enterprise.json one.pptx --slide metrics
node scripts/generate.js examples/demo.json demo.pptx
python scripts/validate.py demo.pptx --theme technical-learning --report qa.json
python scripts/render.py demo.pptx qa
python scripts/extract-theme.py assets/references/corporate-report.pptx
```

## 相容性及遷移
原 11 個 layout、兩套 theme、既有普通 plan、generate/validate/render/build 等 CLI 保留。v0.2 中未指定 mode 的 plan 預設 adaptive；舊 custom layout 必須明定 deck mode=custom；既有自訂配色、themeOverrides、任意 PptxGenJS options 不再允許。舊版 warningDisposition 字串改為物件，不接受舊版 review/manifest；重建即可。舊版根目錄 demo.pptx/contact-sheet 是歷史參考，v0.3 驗證範例請見 examples/generated。

## 檔案
- SKILL.md：Agent 工作流程
- schemas/deck.schema.json：JSON contract
- lib/components.js、lib/render-slide.js：元件及逐頁 renderer
- themes/：原始固定設計系統
- config/lint-rules.json、scripts/validate*.py、scripts/content-qa.py：規則與檢查
- scripts/build.py：統一品質關卡
- examples/：舊 plan、新 plan、生成的測試簡報及 QA 證據
- tests/：回歸與負向測試
- references/component-guide.md：元件用法
- CHANGELOG.md、TEST_REPORT.md、THIRD_PARTY_NOTICES.md

## 限制
文字 overflow、形狀碰撞和水平垂直連線為啟發式；不能保證渲染完整或理解內容真偽。不支援任意 master/layout 匯入、所有 OOXML 繼承樣式、圖片資產管理、複雜圖像或自動語意評分。本版本不包含獨立視覺模型、自動修復程式、並行子 Agent、真正的單頁 PPTX patch、外部權限隔離、簽署或防竄改伺服器。PowerPoint 桌面版未測試。參考檔只是原始設計來源，非本版合規認證。
