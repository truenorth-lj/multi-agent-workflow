# Multi-agent workflow

[English](README.md)

![三個小機器人在任務板上貼便條，主控機器人悠閒喝咖啡](docs/images/banner.zh-TW.svg)

一個 agent 帶好幾個 agent 時，它們會一直傳訊息給它。每則訊息都打斷工作，也占用它的 context。這個 plugin 改用共用的任務板（board）：小代理把狀態寫上去，有事需要處理時主控才處理。

![沒有 board 時，主控被訊息淹沒；有 board 時，主控很從容](docs/images/compare.zh-TW.svg)

## 為什麼做這個

2026 年 12 月，我們用這種方式做了一個真實的軟體專案，約九天：一個主控、很多個長時間工作的 agent，習慣到處互傳訊息（steer）。後來我們回頭整理 session 紀錄：

| 統計項目 | 結果 |
| --- | --- |
| agent session 收到的訊息 | 11,199 則，不含每個小代理的第一份派工 |
| 其中 agent 傳給 agent | 3,495 則，約 31% |
| 其中真人輸入 | 963 則，約 9% |
| agent 互傳的訊息，真的需要立刻處理 | 抽樣 240 則，占 50–56% |
| 可以等，或根本不必發 | 同一份抽樣，占 44–50% |
| agent 訊息引發的回合，估計占總成本 | 約 26% |
| session 塞滿而必須壓縮 | 305 次 |

訊息本身很短，貴的是它引發的事：agent 停下手上的工作、重讀整份 context、判斷，然後常常再回一則，又打斷另一個 agent。

所以我們不再傳「還在做」和「收到」。狀態寫在 board 上，只有提問、成果或逾期才叫醒主控。

這些是**使用 board 之前**的數字，只來自一個專案。成本是用 token 數和相對價格估算的，而且那些回合有一部分是有用的工作，所以 26% 不等於能省下的量。我們還沒有公平的前後比較，有了會補在這裡。

## 為什麼不直接用原生 subagent？

小工作就該直接用。幾分鐘就有答案的事，原生 subagent 更簡單也更好。

這個 plugin 也不是要取代它。在 Claude Code 和 Codex 上，小代理**就是**原生 subagent，我們換掉的是「回報方式」。同時開好幾個、又要做很久時，只靠原生回報會遇到這些問題：

| 問題 | 只用原生 subagent | 加上 board |
| --- | --- | --- |
| **結果塞滿主控** | 每份結果都回到主對話。[Claude Code 官方文件](https://code.claude.com/docs/en/sub-agents)也提醒，大量詳細結果會用掉很多 context | 只有短短一列：狀態、連結、問題。細節留在檔案，需要時才讀 |
| **提問沒有固定的地方** | 小代理可能自己猜、提早結束，或傳一則跟其他訊息搶注意力的訊息 | 標成 `blocked` 並寫下問題，回答前會一直留著，小代理等回覆 |
| **沒消息看起來像在進行** | 兩個平台的文件裡，我們都沒找到 subagent 的期限設定，卡住很容易沒發現 | 每項任務都有期限，過了就顯示逾期 |
| **計畫只在一個對話裡** | 誰做什麼、決定了什麼，都在主控的 context。壓縮或換 session 就可能遺失 | 存在磁碟上，新主控可以接手 |
| **兩個小代理做同一件事** | 以為舊的停了而換人，結果兩個都可能回報 | 一項只有一個負責人。回報過的小代理被換掉後，再回報會被拒絕 |
| **每個平台都不同** | 工具、限制和訊息方式各不相同 | 到哪裡都是同一個 board、同一套規則 |

**它解決不了的事**

- 小代理改到同一個檔案，一樣會衝突。要各用一份 worktree，skill 會要求主控這樣做。
- 小代理如果是原生 subagent，仍然跟著所屬的 session。session 結束後 board 還記得任務，但要重新開小代理。
- 在 Claude Code，subagent 結束時還是會叫醒主控一次。skill 會要求那則訊息只寫一行。
- 它本身不會省 token。agent 越多，花費越高。

**Claude Code 的 agent teams** 是最接近的原生功能，有共用任務清單，agent 之間也能傳訊。它[還在實驗階段、預設關閉](https://code.claude.com/docs/en/agent-teams)，而且只能在 Claude Code 使用。如果適合你，就用它。這個 plugin 多了期限、處理前不會消失的回報、換 session 接手，以及在 Codex 也能用同一套做法。

以上依 2026 年 12 月的官方文件整理。這些功能變得很快，發現過時請開 issue 告訴我們。

## 工作流程

![五個步驟：你說目標、主控拆任務、小代理動手、board 通知、主控驗收](docs/images/steps.zh-TW.svg)

只有一份 skill 和一個 Python 檔。不需要伺服器、帳號或其他套件。

## 安裝

需要 Python 3.9 以上，支援 macOS 與 Linux。

**Claude Code**

```sh
claude plugin marketplace add truenorth-lj/multi-agent-workflow
claude plugin install multi-agent-workflow@multi-agent-workflow
```

**Codex**

```sh
codex plugin marketplace add truenorth-lj/multi-agent-workflow
codex plugin add multi-agent-workflow@multi-agent-workflow
```

**OpenClaw**

下載這個 repo，把 `skills/multi-agent-workflow` 複製到 OpenClaw workspace 的 `skills` 資料夾。

**Hermes Agent**

```sh
hermes skills install truenorth-lj/multi-agent-workflow/skills/multi-agent-workflow
```

**Gemini CLI**

```sh
gemini extensions install https://github.com/truenorth-lj/multi-agent-workflow
```

**Cursor 和其他會讀 `SKILL.md` 的 agent**

```sh
npx skills add truenorth-lj/multi-agent-workflow
```

也可以直接把 `skills/multi-agent-workflow` 複製到它的 skills 資料夾。

## 使用

說清楚要什麼、怎樣算完成、不能做什麼：

```text
用 multi-agent-workflow skill。
目標：匯出功能支援 CSV 與 PDF，說明文件也寫清楚。
完成條件：兩種檔案都能下載，打開後內容正確。
不要：部署。
```

在 Claude Code 也可以輸入 `/multi-agent-workflow:multi-agent-workflow`，後面接目標。

跟你對話的 agent 會成為主控：拆任務、開小代理、回答問題、驗收，最後向你回報。如果一個 agent 就能做完，它應該直接告訴你，不走這套流程。

想知道進度，說「給我看 board」就好。

## 範例

你要做 CSV 和 PDF 匯出，還有說明文件。主控開了三項任務和三個小代理。過一會兒，board 會像這樣（有刪減）：

![board 範例：CSV 任務可以驗收，PDF 任務有問題要問，說明文件還在進行](docs/images/example.zh-TW.svg)

主控一次處理完兩項：

1. **csv** 做完了。主控自己跑一次檢查，你有授權的話就合併 PR，然後關閉任務。
2. **pdf** 有問題。主控直接在 board 上回答，小代理讀到後繼續做：

   ```console
   $ board ack export pdf --rev 1 --reply "預設用 A4，使用者多半在歐洲。"
   $ board wait-reply export pdf        # 由小代理執行
   reply: 預設用 A4，使用者多半在歐洲。
   ```

3. **docs** 還在進行，不去打擾它。

全部完成，或真的需要你決定時，主控才會找你。

## Board 怎麼運作

| 狀態 | 意思 | 叫醒主控 |
| --- | --- | --- |
| `working` | 進行中 | 否 |
| `blocked` | 需要決定 | 是 |
| `ready`／`done` | 可以驗收／已完成 | 是 |
| `failed` | 做不成 | 是 |

- **回報不會漏**：主控標記處理之前，回報會一直留著，即使小代理已經去做別的。主控處理到一半有新回報，就必須重看一次。
- **沒消息也會發現**：每個任務都有期限，小代理沒動靜就會顯示逾期。
- **一個任務只有一個負責人**：先認領的就是負責人。被換掉的小代理如果回報過，就不能再寫入。
- **等待不花 token**：檢查 board 的是小程式，不是模型。

資料是一般的 JSON 檔，放在 `~/.multi-agent-workflow/`，可用 `BOARD_ROOT` 改位置。完整指令見 [board 說明](docs/board.zh-TW.md)。

## 支援平台

| 平台 | 小代理 | 主控怎麼被叫醒 | 狀態 |
| --- | --- | --- | --- |
| Claude Code | 背景子代理，或 `claude --bg` | 檢查結束時自動叫醒 | 用子代理完整跑過；`claude --bg` 未測 |
| Codex | 內建子代理 | 不會被叫醒，留在同一回合等待 | 用 `codex exec` 完整跑過 |
| T3 Code | 獨立 thread | 自動叫醒 | 原始版本日常使用中；這個打包版未在上面測過 |
| OpenClaw | `sessions_spawn` | 檢查結束時由事件叫醒 | 依官方文件撰寫，還沒完整跑過 |
| Hermes Agent | `delegate_task` | 檢查結束時由通知叫醒 | 依官方文件撰寫，還沒完整跑過 |
| 其他 | 看平台提供什麼 | 看平台 | 未測 |

「完整跑過」是指一個兩名小代理的小專案：小代理提問、主控在 board 回覆，兩項都驗收、合併、關閉。測試環境為 macOS、Claude Code 2.1.358 與 Codex CLI 0.180.0。

## 限制

- 只能在同一台電腦上使用，不同機器的 agent 不能共用 board。
- agent 越多，用的 token 越多。工作真的能同時進行時才划算。
- board 上的名稱只防寫錯，不是安全機制。小代理的權限由你的 agent 平台決定。
- 不支援 Windows，因為用到 POSIX 檔案鎖。

## 開發

```sh
./tests/run.sh
claude plugin validate . --strict
```

## 授權

[MIT](LICENSE)
