#!/usr/bin/env python3
"""Draw the README pictures. Run: python3 docs/images/build.py"""
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, PAPER = "#34344e", "#fff8ec"
CORAL, MINT, SKY, LILAC, SUN = "#ff9b85", "#8fdcc0", "#92c9f7", "#c5b1f5", "#ffd66e"
SANS = "ui-rounded,'SF Pro Rounded','Hiragino Maru Gothic ProN','PingFang TC','Noto Sans TC','Microsoft JhengHei','Segoe UI',sans-serif"
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,monospace"


def text(x, y, value, size=20, weight=600, fill=INK, anchor="middle", font=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(value)}</text>')


def lines(x, y, value, size=18, gap=1.35, **style):
    return "".join(text(x, y + i * size * gap, part, size, **style) for i, part in enumerate(value.split("\n")))


def box(x, y, w, h, r=20, fill="#fff", stroke=INK, width=3, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def at(x, y, body, scale=1, turn=0):
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({scale})">{body}</g>'


FACES = {
    "happy": '<path d="M-20 1q6-9 12 0M8 1q6-9 12 0M-6 8q6 6 12 0"/>',
    "calm": '<path d="M-20-2q6 7 12 0M8-2q6 7 12 0M-5 9q5 4 10 0"/>',
    "focus": '<path d="M-14-5v9M14-5v9M-5 11h10"/>',
    "wow": '<path d="M-14-6v8M14-6v8"/><circle cy="10" r="3.5"/>',
    "dizzy": '<path d="M-20-6l10 9M-10-6l-10 9M10-6l10 9M20-6l-10 9M-8 12q4-5 8 0t8 0"/>',
}


def robot(color, face="happy", left=(-54, 66), right=(54, 66), holds=""):
    """A robot about 110 wide and 155 tall; (0, 0) is the middle of its head."""
    line = f'stroke="{INK}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"'

    def arm(side, hand):
        x, y = hand
        path = f"M{side * 28} 54Q{side * 46} 58 {x} {y}"
        return (f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                f'<path d="{path}" fill="none" stroke="{color}" stroke-width="9.5" stroke-linecap="round"/>')
    return (
        f'<ellipse cy="97" rx="46" ry="7" fill="{INK}" opacity=".12"/>'
        f'<path d="M0-38v-14" {line}/><circle cy="-57" r="7" fill="{SUN}" {line}/>'
        f'<rect x="-26" y="78" width="20" height="17" rx="8" fill="{color}" {line}/>'
        f'<rect x="6" y="78" width="20" height="17" rx="8" fill="{color}" {line}/>'
        + arm(-1, left) + arm(1, right) +
        f'<rect x="-32" y="32" width="64" height="53" rx="20" fill="{color}" {line}/>'
        f'<path d="M0 69c-16-11-11-21-5-21 3 0 5 3 5 5 0-2 2-5 5-5 6 0 11 10-5 21z" fill="#fff" opacity=".9"/>'
        f'<rect x="-56" y="-13" width="14" height="26" rx="7" fill="{SUN}" {line}/>'
        f'<rect x="42" y="-13" width="14" height="26" rx="7" fill="{SUN}" {line}/>'
        f'<rect x="-48" y="-38" width="96" height="74" rx="29" fill="{color}" {line}/>'
        f'<rect x="-35" y="-24" width="70" height="46" rx="19" fill="{INK}"/>'
        f'<g fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{FACES[face]}</g>'
        f'<circle cx="-26" cy="10" r="4.5" fill="{CORAL}" opacity=".85"/><circle cx="26" cy="10" r="4.5" fill="{CORAL}" opacity=".85"/>'
        + holds)


def note(color, label="", w=92, h=62, size=15):
    body = box(-w / 2, 0, w, h, 8, color, width=2.5) + f'<circle cy="4" r="5.5" fill="{CORAL}" stroke="{INK}" stroke-width="2"/>'
    return body + (text(0, h / 2 + 9, label, size, 700) if label else "")


def board(w, h):
    return box(0, 0, w, h, 22, "#c98f5f", width=4) + box(13, 13, w - 26, h - 26, 13, "#f3d3a6", width=2.5)


def mug():
    return ('<path d="M12-6h9a7 7 0 0 1 0 15h-9" fill="none" stroke="%s" stroke-width="4"/>' % INK
            + box(-14, -13, 28, 28, 7, "#fff")
            + '<path d="M-5-21q-5-6 0-11M6-21q-5-6 0-11" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" opacity=".45"/>' % INK)


def bubble(w, value, fill="#fff", size=16, tail=-1):
    x = tail * w * .22
    return (f'<path d="M{x - 9} 17l{9 + tail * 14} 23l{9 - tail * 14}-23z" fill="{fill}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            + box(-w / 2, -21, w, 42, 19, fill, width=2.5)
            + f'<rect x="{x - 9}" y="12" width="20" height="7" fill="{fill}"/>' + text(0, 6, value, size, 700))


def spark(x, y, size=9, fill=SUN):
    s = size
    return f'<path transform="translate({x} {y})" d="M0-{s}Q0 0 {s} 0 0 0 0 {s} 0 0-{s} 0 0 0 0-{s}z" fill="{fill}"/>'


def page(w, h, label, body, fill=PAPER):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, True)}">'
            f'<rect width="{w}" height="{h}" rx="28" fill="{fill}"/>{body}</svg>\n')


def banner(t):
    dots = "".join(spark(x, y, s, c) for x, y, s, c in (
        (42, 52, 14, SUN), (560, 64, 11, LILAC), (1140, 60, 14, SUN), (52, 330, 10, MINT), (640, 150, 11, CORAL), (1150, 250, 10, SKY)))
    left = lines(76, 112, t["tagline"], 42, 1.25, anchor="start", weight=800)
    wall = at(690, 70, board(400, 190)
              + at(82, 34, note(MINT, t["ready"]), turn=-4) + at(200, 40, note(SUN, t["blocked"]), turn=3)
              + at(318, 34, note(SKY, t["working"]), turn=-2)
              + at(140, 114, note("#fff", "", 74, 44), turn=3) + at(260, 116, note(LILAC, "", 74, 44), turn=-4))
    crew = (at(760, 306, robot(MINT, "happy", right=(48, -52))) + at(890, 306, robot(SKY, "wow", left=(-48, -52)))
            + at(1020, 306, robot(LILAC, "happy", right=(50, -50))))
    boss = at(520, 320, robot(CORAL, "calm", right=(52, 54), holds=at(60, 46, mug())), 1.05) + at(405, 287, bubble(136, t["calm"], tail=1))
    floor = f'<path d="M60 413h1080" stroke="{INK}" stroke-width="3" stroke-linecap="round" opacity=".18"/>'
    return page(1200, 440, t["banner_alt"], dots + floor + left + wall + crew + boss)


def compare(t):
    def panel(x, fill, title, good):
        mark = ('<path d="M-8 0l6 7L9-7"/>' if good else '<path d="M-7-7L7 7M7-7L-7 7"/>')
        return (box(x, 24, 560, 392, 26, fill, "none")
                + f'<circle cx="{x + 44}" cy="66" r="17" fill="{MINT if good else CORAL}"/>'
                + f'<g transform="translate({x + 44} 66)" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{mark}</g>'
                + text(x + 74, 74, title, 24, 800, anchor="start"))
    a = panel(24, "#ffe6df", t["before"], False)
    a += at(304, 262, robot(CORAL, "dizzy", left=(-62, 20), right=(62, 20)), 1.05)
    a += at(108, 306, robot(MINT, "wow"), .72) + at(500, 306, robot(SKY, "wow"), .72)
    a += at(130, 158, bubble(150, t["b1"], tail=-1)) + at(300, 128, bubble(140, t["b2"], tail=1)) + at(468, 158, bubble(150, t["b3"], tail=1))
    a += at(196, 214, bubble(96, t["b4"], tail=-1)) + at(424, 214, bubble(104, t["b5"], tail=1))
    b = panel(616, "#e2f6ee", t["after"], True)
    b += at(736, 98, board(252, 142) + at(56, 30, note(MINT, "✓", 58, 46, 22), turn=-4) + at(126, 33, note(SUN, "?", 58, 46, 22), turn=3)
            + at(196, 30, note(SKY, "…", 58, 46, 22), turn=-3) + text(126, 113, t["board"], 16, 700))
    b += at(700, 292, robot(MINT, "happy", right=(58, -14)), .8) + at(836, 294, robot(SKY, "focus"), .74)
    b += at(1074, 278, robot(CORAL, "calm", left=(-52, 54), holds=at(-62, 46, mug())), .95) + at(1090, 172, bubble(146, t["calm2"], tail=-1))
    foot = {"size": 18, "weight": 600, "fill": "#5d5d7a"}
    return page(1200, 440, t["compare_alt"], a + b + text(304, 396, t["before_note"], **foot) + text(896, 396, t["after_note"], **foot), "none")


def steps(t):
    art = [
        at(0, 0, box(-40, -46, 80, 98, 12, "#fff") + f'<path d="M-24-22h48M-24-2h48M-24 18h28" stroke="{INK}" stroke-width="4" stroke-linecap="round" opacity=".5"/>'
           + spark(40, -44, 16)),
        at(0, 0, at(-26, 0, robot(CORAL, "focus", right=(62, 12)), .72) + at(48, -40, note(MINT, "", 42, 32), turn=6) + at(54, 0, note(SKY, "", 42, 32), turn=-5)
           + at(46, 40, note(LILAC, "", 42, 32), turn=4)),
        at(0, 0, at(-44, 6, robot(MINT, "focus"), .52) + at(44, 6, robot(SKY, "happy"), .52) + at(0, 24, robot(LILAC, "focus"), .56)),
        at(0, 0, at(-54, -48, board(108, 84) + at(32, 21, note(MINT, "", 30, 26)) + at(74, 21, note(SUN, "?", 34, 32, 16)))
           + f'<circle cx="54" cy="-46" r="15" fill="{CORAL}" stroke="{INK}" stroke-width="3"/>' + text(54, -39, "!", 20, 800)),
        at(0, 0, at(0, 0, robot(CORAL, "happy", left=(-58, -20), right=(58, -20)), .8) + spark(-62, -44, 13) + spark(64, -40, 13, MINT)),
    ]
    out = ""
    for i, (picture, (title, detail)) in enumerate(zip(art, t["steps"])):
        x = 124 + i * 238
        out += box(x - 102, 40, 204, 300, 24, "#fff", "#e8dcc6", 2.5) + at(x, 138, picture)
        out += f'<circle cx="{x - 84}" cy="58" r="19" fill="{SUN}" stroke="{INK}" stroke-width="3"/>' + text(x - 84, 65, str(i + 1), 19, 800)
        out += text(x, 252, title, 21, 800) + lines(x, 282, detail, 16, weight=500, fill="#5d5d7a")
        if i < 4:
            out += f'<path d="M{x + 109} 190h18m-7-7l7 7l-7 7" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    loop = (f'<path d="M1076 352v18q0 14-14 14H614q-14 0-14-14v-18m-8 9l8-9l8 9" fill="none" stroke="{CORAL}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            + text(838, 409, t["loop"], 17, 700, "#b5533c"))
    return page(1200, 428, t["steps_alt"], out + loop)


def example(t):
    """The text is real output of `board.py list`, with the revision and due time left out."""
    rows = [("! ready", "csv", t["csv"], MINT, [("pr", "https://github.com/you/app/pull/12"), ("owner", "worker-csv")]),
            ("! blocked", "pdf", t["pdf"], SUN, [("need", t["need"]), ("owner", "worker-pdf")]),
            ("-", "docs", t["docs"], SKY, [("owner", "worker-docs")])]
    out = box(24, 24, 780, 372, 20, "#282a42", "none")
    out += "".join(f'<circle cx="{52 + i * 24}" cy="50" r="7" fill="{c}"/>' for i, c in enumerate((CORAL, SUN, MINT)))
    mono = {"anchor": "start", "font": MONO, "extra": 'xml:space="preserve"'}
    out += text(48, 96, "$ board list export", 18, 600, "#a9adcf", **mono)
    y = 134
    for mark, name, title, color, fields in rows:
        out += text(48, y, mark, 18, 700, color, **mono) + text(170, y, f"{name:<6}{title}", 18, 700, "#fff", **mono)
        for key, value in fields:
            y += 27
            out += text(170, y, f"{key}: {value}", 17, 400, "#a9adcf", **mono)
        y += 40
    side = [(MINT, t["ex_ready"]), (SUN, t["ex_blocked"]), (SKY, t["ex_working"])]
    for (color, value), top in zip(side, (112, 206, 300)):
        out += f'<path d="M812 {top + 21}h22" stroke="{color}" stroke-width="5" stroke-linecap="round"/>'
        out += box(842, top - 14, 226, 70, 18, "#fff", color, 3.5) + lines(955, top + (14 if "\n" in value else 27), value, 16, weight=700)
    out += at(1130, 270, robot(CORAL, "happy", left=(-46, 4)), .82)
    return page(1200, 420, t["example_alt"], out)


ICON = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><rect width="512" height="512" fill="{PAPER}"/>'
        + at(256, 218, robot(CORAL, "happy"), 2.75) + spark(84, 92, 30) + spark(432, 110, 24, MINT) + "</svg>\n")

WORDS = {
    "en": {
        "tagline": "Run many coding agents\nwithout them interrupting\neach other.",
        "ready": "ready", "blocked": "blocked?", "working": "working", "calm": "All quiet.",
        "banner_alt": "Three small robots pin notes on a task board while the controller robot calmly drinks coffee",
        "before": "Everyone messages the controller", "after": "Everyone writes on the board",
        "b1": "50% done!", "b2": "Got it!", "b3": "A or B??", "b4": "Hello?", "b5": "Done!",
        "calm2": "One question.", "board": "Task board",
        "before_note": "Every message breaks its focus", "after_note": "It is told only when something needs it",
        "compare_alt": "Without a board, worker messages overwhelm the controller. With a board, it stays calm.",
        "steps": [("You set the goal", "what, how to check,\nwhat is off limits"), ("It splits the work", "one task each,\nwith a due time"),
                  ("Workers build", "side by side, each\nin its own copy"), ("The board calls", "a question, a result,\nor a missed due time"),
                  ("It checks", "answers, merges,\nreports to you")],
        "loop": "repeat until every task is closed",
        "steps_alt": "Five steps: you set the goal, the controller splits it, workers build, the board calls when needed, the controller checks and reports",
        "csv": "Export to CSV", "pdf": "Export to PDF", "docs": "Explain both formats", "need": "A4 or Letter by default?",
        "ex_ready": "Finished:\ncheck it", "ex_blocked": "Has a question:\nanswer it", "ex_working": "Busy: leave it alone",
        "example_alt": "Example board: the CSV task is ready to check, the PDF task asks a question, the docs task is in progress",
    },
    "zh-TW": {
        "tagline": "同時開很多 coding agent，\n不會互相打斷。",
        "ready": "可驗收", "blocked": "有問題？", "working": "進行中", "calm": "很安靜～",
        "banner_alt": "三個小機器人在任務板上貼便條，主控機器人悠閒喝咖啡",
        "before": "大家都傳訊息給主控", "after": "大家都寫在 board 上",
        "b1": "做到一半了！", "b2": "收到！", "b3": "選 A 還是 B？", "b4": "在嗎？", "b5": "做完了！",
        "calm2": "只有一個問題", "board": "任務板",
        "before_note": "每則訊息都打斷它的工作", "after_note": "有事需要處理時才通知它",
        "compare_alt": "沒有 board 時，主控被訊息淹沒；有 board 時，主控很從容",
        "steps": [("你說目標", "要什麼、怎樣算完成、\n不能做什麼"), ("主控拆任務", "一人一項，\n各有期限"), ("小代理動手", "同時進行，\n各用一份程式碼"),
                  ("board 通知", "有問題、有成果，\n或是逾期了"), ("主控驗收", "回答、合併，\n再向你回報")],
        "loop": "重複到每項任務都關閉",
        "steps_alt": "五個步驟：你說目標、主控拆任務、小代理動手、board 通知、主控驗收",
        "csv": "匯出 CSV", "pdf": "匯出 PDF", "docs": "說明兩種格式", "need": "預設用 A4 還是 Letter？",
        "ex_ready": "做完了：\n去驗收", "ex_blocked": "有問題：\n回答它", "ex_working": "進行中：不用管",
        "example_alt": "board 範例：CSV 任務可以驗收，PDF 任務有問題要問，說明文件還在進行",
    },
}

if __name__ == "__main__":
    for language, words in WORDS.items():
        for name, draw in (("banner", banner), ("compare", compare), ("steps", steps), ("example", example)):
            (HERE / f"{name}.{language}.svg").write_text(draw(words), encoding="utf-8")
    (HERE / "icon.svg").write_text(ICON, encoding="utf-8")
