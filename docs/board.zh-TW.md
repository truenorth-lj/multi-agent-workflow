# Board 說明

[English](../plugins/multi-agent-workflow/skills/multi-agent-workflow/references/board.md)

這份給人看。agent 讀的是英文版，內容相同；兩份不一致時以英文版為準。

`board` 代表 `python3 <這個 skill 的絕對路徑>/scripts/board.py`。需要 Python 3.9 以上，支援 macOS 與 Linux，不用裝套件。

除了 `list` 和 `gate`，每個指令都要加 `--as <名字>`。主控用 `controller`（換手後用新名字，例如 `controller-2`），每個小代理各用一個不重複的名字，例如 `worker-api`。不要省略，因為子代理可能沿用上層的環境變數。名字只防寫錯，不是安全機制。

## 指令

```sh
# 主控
board init my-goal --as controller
board open my-goal api --title "修好 API 重試" --due 4h --as controller
board wait my-goal --as controller
board list my-goal --pending
board ack my-goal api --rev 2 --reply "選 A，可以沿用舊格式" --as controller
board ack my-goal api --rev 2 --due 2h --as controller
board close my-goal api --rev 3 --as controller
board open my-goal api --title "修好 API 重試" --due 4h --replace --rev 3 --as controller
board takeover my-goal --previous controller --as controller-2

# 小代理
board post my-goal api --state working --as worker-api
board post my-goal api --state ready --pr https://github.com/o/r/pull/1 --sha <完整 40 碼 SHA> --as worker-api
board post my-goal api --state ready --evidence /絕對路徑/result.md --as worker-api
board post my-goal api --state blocked --need "選 A 還是 B？" --as worker-api
board wait-reply my-goal api --as worker-api
```

| 狀態 | 意思 | 必填 | 叫醒主控 |
| --- | --- | --- | --- |
| `working` | 進行中 | 無 | 否 |
| `blocked` | 需要決定 | `--need` | 是 |
| `ready` | 可以驗收或合併 | `--pr` 加 `--sha`，或 `--evidence` | 是 |
| `done` | 已完成，沒有東西要合併 | 同 `ready` | 是 |
| `failed` | 做不成 | `--need` | 是 |

任務過了期限也會叫醒主控。

- **`list` 的標記**：`! ready` 這類是等主控處理；`handled` 是已處理、任務還開著；`-` 是進行中或還沒人認領。
- **`--rev`** 填你在 `list` 看到的版本。如果小代理之後又回報，`ack`、`close` 和 `--replace` 會拒絕，避免漏看，這時重新 `list`。
- **同一任務的多筆回報**會一直留到 `ack`。只有同一個 PR 的新回報會取代舊的。
- **`ack`** 表示該任務列出的回報全部處理完，任務還開著。逾期的任務要同時給新的 `--due`。
- **`close`** 把任務移出 board，名稱不能再用。
- **`--replace`** 換人做。舊的小代理如果回報過，就不能再寫入；從沒回報過的擋不住，所以要先停掉它。
- **`wait`** 在有待處理、出錯，或到達 `--max`（預設 110m）時結束。每隔 `--every`（預設 15m）檢查一次，等待時不花 token。最新的 `wait` 會取代舊的。
- **`wait-reply`** 在主控處理或關閉任務，或到達 `--max`（預設 9m）時結束。
- **`gate`** 給排程用，只檢查一次：結束碼 75 表示沒事，其他都要叫醒主控。

每筆回報上限 1 KB，`--need` 300 字，`--reply` 1,000 字。細節寫在檔案裡，再附上路徑。

資料是一般的 JSON 檔，放在 `~/.multi-agent-workflow/<board>/board/`。可用 `BOARD_ROOT` 改位置，同一個 board 的 agent 都要用同樣的值。不要把密鑰寫上 board。

## 限制

- 全部在同一台電腦上執行，不同機器的 agent 不能共用 board。
- 主控最晚要過一個檢查間隔才看到回報。需要更快就把 `--every` 調短。
- `wait` 沒在跑就不會有人被通知。`list` 會顯示上次檢查時間。
- 有 board 還在使用時不要更新 plugin，小代理手上的是舊路徑。
