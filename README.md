# PPT Designer

以「資料驅動、可編輯、可驗證」為核心的 PowerPoint 生成流程。使用者提供主題、受眾、資料與參考來源後，由 AI Agent 搭配 `pptx-designer` skill 產生 JSON deck plan，再經過 schema 驗證、元件渲染、PPTX lint、內容 QA、視覺檢查與完整性檢查，最後才輸出可交付的 PPTX。

## 架構

```mermaid
flowchart TB
    A["使用者需求與參考資料<br/>報告目標・頁數・內容・主題"] --> B["AI Agent + Skill<br/>內容規劃・模式與版型選擇"]
    B --> C["Deck Plan — JSON<br/>JSON Schema + Semantic Validation"]
    C --> D1["Design System<br/>固定色票・字型・間距"]
    C --> D2["Component Library<br/>受控元件與版型"]
    D1 --> E["Slide Renderer<br/>逐頁生成可編輯 PPTX"]
    D2 --> E
    E --> F["Quality Gate<br/>PPTX Lint・Content QA・Visual Review・Integrity Check"]
    F -->|"失敗：修正 JSON 重建"| C
    F -->|"通過：正式交付"| G["Published PPTX<br/>簡報・版本紀錄・QA 報告・審查證據"]
```

各層對應到專案內容：

- `SKILL.md`：Agent 的生成規範、模式選擇與出版門檻。
- `schemas/deck.schema.json`：deck plan 的 JSON contract。
- `themes/`：`technical-learning` 與 `corporate-report` 的設計系統。
- `lib/`：受控元件與投影片渲染器。
- `scripts/`：plan 驗證、建置、PPTX lint、內容 QA、渲染與主題抽取。
- `examples/`：可執行的 plan、skill 內建範例與兩個完成 showcase。

## 主要能力

- 以 JSON plan 取代逐頁手工拼接，保留穩定 slide ID 與來源追溯。
- 產出原生、可編輯的 PowerPoint；表格、圖表、流程與程式碼區塊不以單張圖片取代。
- 內建兩套主題：技術內容使用 `technical-learning`，商務報告使用 `corporate-report`。
- 支援 `strict`、`adaptive`、`custom` 三種模式；`custom` 需要明確授權。
- 以 Quality Gate 阻止未通過 lint、內容檢查、視覺檢查或完整性檢查的 deck 發布。
- 保留 `plan.json`、`qa.json`、`content-qa.json`、preview、manifest 與 review 證據。

## 專案結構

```text
.
├── .agents/skills/pptx-designer/     # 已整合的 PPTX Designer skill
│   ├── SKILL.md
│   ├── schemas/                      # JSON Schema
│   ├── themes/                       # 設計系統
│   ├── lib/                          # 元件與 renderer
│   ├── scripts/                      # build / validate / render / QA
│   ├── examples/                     # plan 與 skill 內建範例
│   └── tests/                        # smoke、plan、enterprise、gate tests
├── examples/showcase/                # 已完成且附 QA 證據的簡報
│   ├── transactional-outbox-corporate-report/
│   └── playwright-technical-learning-v2/
├── playwright-technical-learning*.json
└── transactional-outbox-corporate-report.json
```

## 安裝

需求：Node.js 18+、Python 3.10+、LibreOffice、fontconfig，以及可用的 `Microsoft JhengHei`／`Consolas` 字型。若在 Windows 執行，建議使用 WSL；也可以在 PowerShell 中使用已安裝的 Python、Node.js 與 LibreOffice。

```powershell
npm --prefix .agents/skills/pptx-designer install
python -m venv .venv
.venv\Scripts\python -m pip install -r .agents/skills/pptx-designer/requirements.txt
```

## 生成簡報

先以範例 plan 建置到工作目錄：

```powershell
python .agents/skills/pptx-designer/scripts/build.py `
  .agents/skills/pptx-designer/examples/technical-learning-enterprise.json `
  .\work
```

建置完成後，先檢查 `work/builds/v001/` 中的 `qa.json`、`content-qa.json`、`preview/` 與 contact sheet。所有頁面都必須以完整尺寸檢查，確認文字、對齊、間距、對比、圖表單位、來源與頁碼。

確認 review 證據後，才能發布：

```powershell
python .agents/skills/pptx-designer/scripts/build.py `
  .agents/skills/pptx-designer/examples/technical-learning-enterprise.json `
  .\work `
  --publish .\work\builds\v001 `
  --review .\review.json
```

`review.json` 必須包含實際 deck hash、`approved: true`、所有已檢查的 1-based slide 編號，以及對 `qa.json` warning 的處置說明。未完成實際預覽檢查時，不得宣稱通過或發布。

常用檢查指令：

```powershell
python .agents/skills/pptx-designer/scripts/validate-plan.py PLAN.json
node .agents/skills/pptx-designer/scripts/generate.js PLAN.json preview.pptx --slide metrics
python .agents/skills/pptx-designer/scripts/validate.py preview.pptx --theme technical-learning --report qa.json
python .agents/skills/pptx-designer/scripts/render.py preview.pptx preview
npm --prefix .agents/skills/pptx-designer test
```

## 模式與元件

| 模式 | 用途 | 限制 |
| --- | --- | --- |
| `strict` | 標準化、固定版型的例行簡報 | 僅能使用已註冊 layout 與主題設定 |
| `adaptive` | 預設模式，使用 12×12 grid 排版 | 使用核准的元件與不重疊區域 |
| `custom` | 有明確需求的特殊版面 | 仍須遵守核准色彩、字型、元件與 QA；需明確授權 |

目前元件庫包含 `card`、`bullet-list`、`code-block`、`text`、`process-flow`、`kpi`、`table`、`chart`。元件只能使用 schema 與 component guide 定義的欄位與選項；不要為了讓 deck 通過而修改 renderer、schema 或 lint policy。

## 完成範例

兩個 showcase 都包含 `deck.pptx`、原始 `plan.json`、`qa.json`、`content-qa.json`、preview、manifest 與 review（若已發布）：

| 範例 | 主題 | 內容 | 連結 |
| --- | --- | --- | --- |
| Transactional Outbox | `corporate-report` | 6 頁企業架構與實作報告，使用流程、表格、程式碼與 checklist | [`deck.pptx`](examples/showcase/transactional-outbox-corporate-report/deck.pptx) · [`plan.json`](examples/showcase/transactional-outbox-corporate-report/plan.json) |
| Playwright E2E | `technical-learning` | 5 頁技術教學，使用 CI/CD 流程、程式碼、工具比較、KPI 與圖表 | [`deck.pptx`](examples/showcase/playwright-technical-learning-v2/deck.pptx) · [`plan.json`](examples/showcase/playwright-technical-learning-v2/plan.json) |

## 品質原則

1. 每頁只保留一個主要訊息；細節放在 speaker notes。
2. 所有事實、數字與外部資料都要保留來源；沒有證據的內容標示為假設或合成資料。
3. 優先修正 plan 的內容與版面，不直接修改 renderer 或繞過品質規則。
4. 只要任一 Quality Gate 失敗，就回到 JSON plan 修正並重新完整建置；未通過的版本不進入 `published`。
5. LibreOffice 預覽可作為渲染檢查，但不能宣稱等同於 PowerPoint Desktop 測試。

更完整的操作規範請參考 [pptx-designer skill](.agents/skills/pptx-designer/SKILL.md)、[component guide](.agents/skills/pptx-designer/references/component-guide.md) 與 [quality contract](.agents/skills/pptx-designer/references/quality.md)。
