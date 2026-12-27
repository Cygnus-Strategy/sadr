"""Tests for upstream.py."""
import contextlib
import datetime
import io
import json
import unittest
from unittest import mock

import helpers
import _gh
import upstream

SRC = "https://forum.example.org"


def pr(body, branch="sadr/upkeep", fork=False):
    return {"body": body, "headRefName": branch, "isCrossRepository": fork}


def topic(i, created, **extra):
    return {"id": i, "title": f"Topic {i}", "created_at": created, "posts_count": 1, **extra}


def page(rows, more=True):
    return {"topic_list": {"topics": rows, "more_topics_url": "/latest?page=1" if more else None}}


class LastRead(unittest.TestCase):
    def test_newest_line_for_the_source_wins(self):
        prs = [pr(f"## Run\n- 5 minutes\n- upstream: {SRC} read through 2026-10-11T04:10Z\n"),
               pr(f"## Run\r\n- upstream: {SRC}/ read through 2026-10-18T04:10Z\r\n", "sadr/facts"),
               pr("- upstream: https://other.example.org read through 2026-10-20T04:10Z")]
        self.assertEqual(upstream.stamp(upstream.last_read(prs, SRC, helpers.NOW)), "2026-10-18T04:10Z")

    def test_forks_other_branches_and_future_times_do_not_count(self):
        line = f"- upstream: {SRC} read through 2026-10-18T04:10Z"
        prs = [pr(line, fork=True), pr(line, "feat/x"), pr(line.replace("10-18", "10-30"))]
        self.assertIsNone(upstream.last_read(prs, SRC, helpers.NOW))

    def test_the_run_line_reads_back(self):
        with mock.patch.object(upstream, "get", return_value=page([], more=False)):
            res = upstream.topics(SRC, since=helpers.NOW, now=helpers.NOW)
        self.assertEqual(upstream.last_read([pr(res["run_line"])], SRC, helpers.NOW), helpers.NOW)


class Topics(unittest.TestCase):
    def test_reads_pages_until_an_older_topic_and_ignores_pins(self):
        pages = [page([topic(1, "2020-01-01T00:00:00.000Z", pinned=True), topic(9, "2026-10-21T00:00:00.000Z")]),
                 page([topic(8, "2026-10-19T00:00:00.000Z"), topic(7, "2026-10-01T00:00:00.000Z")])]
        with mock.patch.object(upstream, "get", side_effect=pages) as get:
            rows = upstream.new_topics(SRC, helpers.NOW - datetime.timedelta(days=7))
        self.assertEqual([t["id"] for t in rows], [8, 9])
        self.assertEqual(get.call_count, 2)

    def test_first_read_goes_back_the_default(self):
        with mock.patch.object(upstream, "get", return_value=page([], more=False)), \
                mock.patch.object(upstream, "sadr_prs", return_value=[]):
            res = upstream.topics(SRC, repo="acme/app", now=helpers.NOW)
        self.assertEqual(res["since"], "2026-09-22T12:00Z")

    def test_a_list_that_never_ends_is_an_error(self):
        with mock.patch.object(upstream, "get", return_value=page([topic(9, "2026-10-21T00:00:00.000Z")])):
            with self.assertRaises(LookupError):
                upstream.new_topics(SRC, helpers.NOW - datetime.timedelta(days=7))

    def test_not_discourse_is_an_error(self):
        with mock.patch.object(upstream, "get", return_value={"hello": 1}):
            with self.assertRaises(LookupError):
                upstream.new_topics(SRC, helpers.NOW)


class Topic(unittest.TestCase):
    def test_joins_pages_and_marks_staff(self):
        def answer(url):
            n = int(url.rsplit("=", 1)[1])
            return {"id": 5, "title": "T", "created_at": "2026-10-21T00:00:00.000Z", "posts_count": 2, "post_stream": {
                "posts": [{"post_number": n, "created_at": "2026-10-21T00:00:00.000Z", "staff": n == 1,
                           "username": "someone", "cooked": '<p>Moved to <a href="https://a.example/v1">v1</a></p><p>B</p>'}]}}
        with mock.patch.object(upstream, "get", side_effect=answer):
            res = upstream.read_topic(SRC, 5)
        self.assertTrue(res["complete"])
        self.assertEqual([p["staff"] for p in res["posts"]], [True, False])
        self.assertEqual(res["posts"][0]["text"], "Moved to v1 (https://a.example/v1)\nB")
        self.assertNotIn("someone", json.dumps(res))


class Main(unittest.TestCase):
    def test_only_plain_https_sources(self):
        for bad in ("http://forum.example.org", "file:///etc/passwd", "https://u:p@forum.example.org", "https://x.org/?a=1"):
            with self.assertRaises(LookupError):
                upstream.base_url(bad)
        self.assertEqual(upstream.base_url("https://Forum.example.org/"), SRC)

    def test_a_failure_exits_1(self):
        err = io.StringIO()
        with mock.patch.object(upstream, "sadr_prs", side_effect=_gh.GhError("gh: HTTP 502")), \
                contextlib.redirect_stderr(err):
            self.assertEqual(upstream.main(["topics", "--repo", "acme/app", "--source", SRC]), 1)
        self.assertIn("HTTP 502", err.getvalue())


if __name__ == "__main__":
    unittest.main()
