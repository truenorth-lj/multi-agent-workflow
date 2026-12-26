# Multi-agent workflow

[English](README.md)

![三個小機器人在任務板上貼便條，主控機器人悠閒喝咖啡](docs/images/banner.zh-TW.svg)

一個 agent 帶好幾個 agent 時，它們會一直傳訊息給它。每則訊息都打斷工作，也占用它的 context。這個 plugin 改用共用的任務板（board）：小代理把狀態寫上去，有事需要處理時主控才處理。

![沒有 board 時，主控被訊息淹沒；有 board 時，主控很從容](docs/images/compare.zh-TW.svg)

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

**其他會讀 `SKILL.md` 的 agent**：把 `plugins/multi-agent-workflow/skills/multi-agent-workflow` 複製到它的 skills 資料夾。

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

資料是一般的 JSON 檔，放在 `~/.multi-agent-workflow/`，可用 `BOARD_ROOT` 改位置。完整指令見 [board 說明](plugins/multi-agent-workflow/skills/multi-agent-workflow/references/board.md)（英文）。

## 支援平台

| 平台 | 小代理 | 主控怎麼被叫醒 | 狀態 |
| --- | --- | --- | --- |
| Claude Code | 背景子代理，或 `claude --bg` | 檢查結束時自動叫醒 | 用子代理完整跑過；`claude --bg` 未測 |
| Codex | 內建子代理 | 不會被叫醒，留在同一回合等待 | 用 `codex exec` 完整跑過 |
| T3 Code | 獨立 thread | 自動叫醒 | 原始版本日常使用中；這個打包版未在上面測過 |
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
