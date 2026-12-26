#!/usr/bin/env python3
"""Run: python3 tests/test_board.py"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "plugins/multi-agent-workflow/skills/multi-agent-workflow/scripts"))
import board  # noqa: E402

SCRIPT = Path(board.__file__).resolve()
SHA = "a" * 40
PR = "https://github.com/o/r/pull/1"


class BoardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dir = self.root / "g" / "board"
        self.run_board("init", "g", me="ctl")

    def run_board(self, *args, me=None, code=0):
        env = {k: v for k, v in os.environ.items() if k not in ("BOARD_AGENT", "T3CODE_THREAD_ID")}
        env["BOARD_ROOT"] = str(self.root)
        if me:
            env["BOARD_AGENT"] = me
        done = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def open(self, task="t", *extra, due="1h", code=0):
        return self.run_board("open", "g", task, "--title", "T", "--due", due, *extra, me="ctl", code=code)

    def post(self, state, *extra, me="w1", task="t", code=0):
        return self.run_board("post", "g", task, "--state", state, *extra, me=me, code=code)

    def ready(self, **kwargs):
        return self.post("ready", "--pr", PR, "--sha", SHA, **kwargs)

    def row(self, task="t"):
        return json.loads((self.dir / "tasks" / f"{task}.json").read_text())

    def expire(self, task="t"):
        row = self.row(task)
        row["due"] = "2020-01-01T00:00:00+00:00"
        (self.dir / "tasks" / f"{task}.json").write_text(json.dumps(row))

    def gate_wakes(self, goal="g", script=SCRIPT, prefix=""):
        line = f'{prefix}"{sys.executable}" "{script}" gate {goal}; [ $? -ne 75 ]'
        env = {**os.environ, "BOARD_ROOT": str(self.root)}
        return subprocess.run(["/bin/sh", "-c", line], env=env, capture_output=True).returncode == 0

    def test_only_reports_that_need_the_controller_wake_it(self):
        self.assertFalse(self.gate_wakes())
        self.open()
        self.assertFalse(self.gate_wakes())
        self.post("working")
        self.assertFalse(self.gate_wakes())
        self.ready()
        self.assertTrue(self.gate_wakes())
        self.assertTrue(self.gate_wakes(), "stays pending until acked")
        self.run_board("ack", "g", "t", "--rev", "2", me="ctl")
        self.assertFalse(self.gate_wakes())
        self.post("blocked", "--need", "decide")
        self.assertTrue(self.gate_wakes())
        self.run_board("close", "g", "t", "--rev", "3", me="ctl")
        self.assertFalse(self.gate_wakes())

    def test_list_tells_handled_reports_from_pending_ones(self):
        def mark():
            return self.run_board("list", "g").splitlines()[1].split(" t [")[0].strip()

        self.open()
        self.assertEqual(mark(), "-")
        self.post("blocked", "--need", "decide")
        self.assertEqual(mark(), "! blocked")
        self.run_board("ack", "g", "t", "--rev", "1", me="ctl")
        self.assertEqual(mark(), "handled")
        self.expire()
        self.assertEqual(mark(), "! overdue")
        self.post("working")
        self.run_board("ack", "g", "t", "--rev", "2", "--due", "1h", me="ctl")
        self.assertEqual(mark(), "-")

    def test_silent_worker_becomes_overdue(self):
        self.open()
        self.expire()
        self.assertTrue(self.gate_wakes())
        self.run_board("ack", "g", "t", "--rev", "0", me="ctl", code=1)
        self.run_board("ack", "g", "t", "--rev", "0", "--due", "1h", me="ctl")
        self.assertFalse(self.gate_wakes())

    def test_acked_report_still_becomes_overdue(self):
        self.open()
        self.ready()
        self.run_board("ack", "g", "t", "--rev", "1", me="ctl")
        self.assertFalse(self.gate_wakes())
        self.expire()
        self.assertTrue(self.gate_wakes())

    def test_gate_fails_open(self):
        self.assertTrue(self.gate_wakes(goal="missing"))
        self.assertTrue(self.gate_wakes(script="/nonexistent.py"))
        self.open()
        (self.dir / "tasks" / "t.json").write_text("{broken")
        self.assertTrue(self.gate_wakes())
        self.assertIn("t.json", self.run_board("list", "g", code=1))
        (self.dir / "tasks").rename(self.dir / "moved")
        self.assertTrue(self.gate_wakes())

    def test_gate_stops_within_a_minute(self):
        self.assertLess(board.GATE_SECONDS, 60)

    def test_hung_gate_is_killed_and_wakes(self):
        slow = self.root / "slow.py"
        slow.write_text(
            f"import sys, time; sys.path.insert(0, {str(SCRIPT.parent)!r}); import board\n"
            "board.GATE_SECONDS = 1; board.Board.rows = lambda self: time.sleep(30)\n"
            "sys.exit(board.main(sys.argv[1:]))\n")
        start = time.monotonic()
        self.assertTrue(self.gate_wakes(script=slow))
        self.assertLess(time.monotonic() - start, 10)

    def start_wait(self, *args, me="ctl"):
        env = {**os.environ, "BOARD_ROOT": str(self.root), "BOARD_AGENT": me}
        process = subprocess.Popen([sys.executable, str(SCRIPT), "wait", "g", *args],
                                   env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        return process

    def wait_started(self):
        for _ in range(100):
            if (self.dir / ".gate").exists():
                return
            time.sleep(0.05)
        self.fail("wait never checked the board")

    def test_wait_ends_when_a_worker_reports(self):
        self.open()
        process = self.start_wait("--every", "1s", "--max", "1m")
        self.wait_started()
        self.post("working")
        time.sleep(1.5)
        self.assertIsNone(process.poll(), "working must not end the wait")
        self.ready()
        self.assertIn("pending: t", process.communicate(timeout=10)[0])
        self.assertEqual(process.returncode, 0)

    def test_wait_ends_at_its_limit(self):
        process = self.start_wait("--every", "1m", "--max", "1s")
        self.assertIn("run wait again", process.communicate(timeout=10)[0])

    def test_wait_ends_on_a_damaged_board(self):
        self.open()
        process = self.start_wait("--every", "1s", "--max", "1m")
        self.wait_started()
        (self.dir / "tasks" / "t.json").write_text("{broken")
        process.communicate(timeout=10)
        self.assertEqual(process.returncode, 1)

    def test_new_controller_can_wait_right_after_takeover(self):
        self.run_board("wait", "g", me="w1", code=1)
        old = self.start_wait("--every", "1m", "--max", "1m")
        self.wait_started()
        self.run_board("takeover", "g", "--previous", "ctl", me="new")
        successor = self.start_wait("--every", "1s", "--max", "1m", me="new")
        self.assertIn("no longer need to wait", old.communicate(timeout=10)[0])
        self.run_board("open", "g", "t", "--title", "T", "--due", "1h", me="new")
        self.ready()
        self.assertIn("pending: t", successor.communicate(timeout=15)[0])

    def test_newest_wait_replaces_a_leftover_one(self):
        self.open()
        old = self.start_wait("--every", "1m", "--max", "1m")
        self.wait_started()
        newest = self.start_wait("--every", "1s", "--max", "1m")
        self.assertIn("replaced", old.communicate(timeout=10)[0])
        self.assertIsNone(newest.poll())
        self.ready()
        self.assertIn("pending: t", newest.communicate(timeout=10)[0])

    def test_wait_checks_once_more_at_its_limit(self):
        self.open()
        process = self.start_wait("--every", "1m", "--max", "3s")
        self.wait_started()
        self.ready()
        self.assertIn("pending: t", process.communicate(timeout=10)[0])

    def test_wait_ends_when_a_task_is_overdue(self):
        self.open()
        process = self.start_wait("--every", "1s", "--max", "1m")
        self.wait_started()
        self.expire()
        self.assertIn("pending: t", process.communicate(timeout=10)[0])

    def test_wait_defaults_fit_a_two_hour_limit(self):
        args = board.parser().parse_args(["wait", "g"])
        self.assertLess(args.max, 7200)
        self.assertLessEqual(args.every, 900)

    def test_ack_refuses_a_row_that_changed(self):
        self.open()
        self.ready()
        self.post("failed", "--need", "tests broke")
        self.assertIn("now rev 2", self.run_board("ack", "g", "t", "--rev", "1", me="ctl", code=1))
        self.run_board("close", "g", "t", "--rev", "1", me="ctl", code=1)

    def test_roles(self):
        self.open()
        self.post("working", me="ctl", code=1)
        self.post("working", me=None, code=1)
        self.post("working")
        self.post("working", me="w2", code=1)
        self.run_board("ack", "g", "t", "--rev", "1", me="w1", code=1)
        self.run_board("open", "g", "x", "--title", "T", "--due", "1h", me="w1", code=1)

    def test_replaced_worker_cannot_reclaim(self):
        self.open()
        self.post("working")
        self.open("t", code=1)
        self.open("t", "--replace", code=1)
        self.open("t", "--replace", "--rev", "1")
        self.post("working", me="w2")
        self.open("t", "--replace", "--rev", "3")
        for old in ("w1", "w2"):
            self.assertIn("another worker", self.post("working", me=old, code=1))
        self.post("working", me="w3")
        self.assertEqual((self.row()["owner"], self.row()["attempt"]), ("w3", 3))

    def test_replace_cannot_hide_a_report(self):
        self.open()
        self.post("working")
        self.ready()
        self.assertIn("now rev 2", self.open("t", "--replace", "--rev", "1", code=1))
        self.assertTrue(self.gate_wakes())
        self.open("t", "--replace", "--rev", "2")
        self.assertFalse(self.gate_wakes())
        self.post("blocked", "--need", "decide", me="w2")
        self.run_board("ack", "g", "t", "--rev", "2", me="ctl", code=1)
        self.assertTrue(self.gate_wakes())

    def test_repeated_post(self):
        self.open()
        self.ready()
        self.assertIn("unchanged", self.ready())
        self.run_board("ack", "g", "t", "--rev", "1", me="ctl")
        self.assertFalse(self.gate_wakes())
        self.ready()
        self.assertTrue(self.gate_wakes(), "the same report after an ack is new work")

    def test_later_posts_do_not_hide_unhandled_reports(self):
        other = "https://github.com/o/r/pull/2"
        self.open()
        self.ready()
        self.post("working")
        self.assertTrue(self.gate_wakes())
        self.assertIn("! ready", self.run_board("list", "g", "--pending"))
        self.post("ready", "--pr", other, "--sha", SHA)
        self.post("blocked", "--need", "decide")
        self.post("working")
        shown = self.run_board("list", "g", "--pending")
        for text in (PR, other, "need: decide"):
            self.assertEqual(shown.count(text), 1, shown)
        self.run_board("ack", "g", "t", "--rev", "4", me="ctl", code=1)
        self.assertTrue(self.gate_wakes(), "a refused ack must clear nothing")
        self.run_board("ack", "g", "t", "--rev", "5", me="ctl")
        self.assertFalse(self.gate_wakes())
        self.assertNotIn("also", self.run_board("list", "g"))

    def test_new_report_on_the_same_pull_request_replaces_the_old_one(self):
        self.open()
        self.ready()
        self.post("working", "--pr", PR)
        self.assertIn(SHA, self.run_board("list", "g"), "working never replaces a report")
        self.post("ready", "--pr", PR, "--sha", "b" * 40)
        shown = self.run_board("list", "g")
        self.assertNotIn(SHA, shown)
        self.assertNotIn("also", shown)

    def test_handled_reports_do_not_come_back(self):
        self.open()
        self.ready()
        self.run_board("ack", "g", "t", "--rev", "1", me="ctl")
        self.post("working")
        self.assertFalse(self.gate_wakes())

    def test_rows_from_before_earlier_existed(self):
        self.open()
        self.ready()
        row = self.row()
        del row["earlier"]
        (self.dir / "tasks" / "t.json").write_text(json.dumps(row))
        self.run_board("list", "g")
        self.post("working")
        self.assertTrue(self.gate_wakes())

    def reply(self, *extra, me="w1", task="t", code=0):
        return self.run_board("wait-reply", "g", task, "--max", "1s", *extra, me=me, code=code)

    def test_worker_reads_the_reply(self):
        self.open()
        self.post("blocked", "--need", "A or B?")
        self.assertIn("no reply yet", self.reply())
        self.run_board("ack", "g", "t", "--rev", "1", "--reply", "Use A", me="ctl")
        self.assertIn("Use A", self.reply())
        self.post("blocked", "--need", "C or D?")
        self.assertIn("no reply yet", self.reply(), "an old reply must not answer a new question")
        self.run_board("ack", "g", "t", "--rev", "2", me="ctl")
        self.assertNotIn("Use A", self.reply())

    def test_reply_reaches_a_worker_that_is_waiting(self):
        self.open()
        self.post("blocked", "--need", "A or B?")
        env = {**os.environ, "BOARD_ROOT": str(self.root), "BOARD_AGENT": "w1"}
        process = subprocess.Popen([sys.executable, str(SCRIPT), "wait-reply", "g", "t", "--max", "1m"],
                                   env=env, stdout=subprocess.PIPE, text=True)
        self.addCleanup(process.stdout.close)
        self.addCleanup(process.kill)
        time.sleep(0.5)
        self.assertIsNone(process.poll())
        self.run_board("ack", "g", "t", "--rev", "1", "--reply", "Use A", me="ctl")
        self.assertIn("Use A", process.communicate(timeout=10)[0])

    def test_wait_reply_ends_when_the_task_is_closed_or_taken(self):
        self.open()
        self.ready()
        self.reply(me="w2", code=1)
        self.run_board("close", "g", "t", "--rev", "1", me="ctl")
        self.assertIn("closed", self.reply())
        self.assertIn("no open task", self.reply(task="missing", code=1))

    def test_reply_has_a_limit(self):
        self.open()
        self.ready()
        self.run_board("ack", "g", "t", "--rev", "1", "--reply", "x" * 1001, me="ctl", code=1)
        self.assertTrue(self.gate_wakes())

    def test_report_rules(self):
        self.open()
        self.post("ready", code=1)
        self.post("blocked", code=1)
        self.post("ready", "--pr", PR, "--sha", "abc123", code=1)
        self.post("ready", "--evidence", "/no/such/file", code=1)
        self.post("blocked", "--need", "x" * 301, code=1)
        self.post("blocked", "--need", "字" * 300, "--pr", "https://h/" + "p" * 200 + "/pull/1", code=1)
        self.post("ready", "--evidence", str(SCRIPT))

    def test_names_cannot_leave_the_board(self):
        for name in ("../x", "a/b", ".hidden", "UPPER"):
            self.open(name, code=1)
        self.run_board("list", "../g", code=1)

    def test_bad_due_times(self):
        for due in ("soon", "0h", "2020-01-01T00:00Z", "2099-01-01T00:00"):
            self.open(due=due, code=1)

    def test_closed_name_is_not_reused(self):
        self.open()
        self.ready()
        self.run_board("close", "g", "t", "--rev", "1", me="ctl")
        self.assertTrue((self.dir / "closed" / "t.json").is_file())
        self.open(code=1)

    def test_failed_close_keeps_the_task(self):
        self.open()
        self.ready()
        (self.dir / "closed").rmdir()
        self.run_board("close", "g", "t", "--rev", "1", me="ctl", code=1)
        self.assertTrue(self.gate_wakes())

    def test_takeover_names_the_current_controller(self):
        self.run_board("init", "g", me="new", code=1)
        self.run_board("takeover", "g", "--previous", "wrong", me="new", code=1)
        self.run_board("takeover", "g", "--previous", "ctl", me="new")
        self.run_board("open", "g", "t", "--title", "T", "--due", "1h", me="ctl", code=1)

    def test_only_one_of_many_claims_wins(self):
        self.open()
        env = {**os.environ, "BOARD_ROOT": str(self.root)}

        def claim(i):
            return subprocess.run([sys.executable, str(SCRIPT), "post", "g", "t", "--state", "working",
                                   "--as", f"w{i}"], env=env, capture_output=True).returncode
        with ThreadPoolExecutor(12) as pool:
            self.assertEqual(sorted(pool.map(claim, range(12))), [0] + [1] * 11)
        self.assertEqual(self.row()["rev"], 1)


if __name__ == "__main__":
    unittest.main()
