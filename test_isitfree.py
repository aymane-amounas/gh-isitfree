import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

loader = importlib.machinery.SourceFileLoader("isitfree", str(Path(__file__).with_name("gh-isitfree")))
isitfree = importlib.util.module_from_spec(importlib.util.spec_from_loader("isitfree", loader))
loader.exec_module(isitfree)


def issue(body="", comments=(), prs=(), state="OPEN", assignees=0, title="t"):
    return {
        "title": title,
        "state": state,
        "body": body,
        "assignees": {"totalCount": assignees},
        "timelineItems": {"nodes": [{"source": {"url": "u/%d" % i, "state": s}} for i, s in enumerate(prs)]},
        "comments": {"nodes": [{"body": c, "author": {"login": "ann"}} for c in comments]},
    }


class Verdict(unittest.TestCase):
    def level(self, **kwargs):
        return isitfree.verdict(issue(**kwargs))[0]

    def test_untouched_issue_is_free(self):
        self.assertEqual(self.level(body="It crashes."), isitfree.FREE)

    def test_open_pull_request_assignee_or_closed_means_taken(self):
        self.assertEqual(self.level(prs=["OPEN"]), isitfree.TAKEN)
        self.assertEqual(self.level(assignees=1), isitfree.TAKEN)
        self.assertEqual(self.level(state="CLOSED"), isitfree.TAKEN)

    def test_abandoned_pull_request_does_not_block(self):
        self.assertEqual(self.level(prs=["CLOSED"]), isitfree.FREE)

    def test_quiet_signals_ask_for_a_check(self):
        for kwargs in (
            {"prs": ["MERGED"]},
            {"comments": ["This looks fixed on `main`."]},
            {"comments": ["I'd like to work on this"]},
            {"comments": ["Yes, I'm planning to implement the fix myself."]},
            {"comments": ["I plan to work on this."]},
            {"body": "I have a patch and can open a PR."},
        ):
            self.assertEqual(self.level(**kwargs), isitfree.CHECK, kwargs)

    def test_quotes_and_unticked_boxes_are_not_claims(self):
        self.assertEqual(self.level(comments=["> I'm working on this"]), isitfree.FREE)
        self.assertEqual(self.level(body="- [ ] I'm willing to submit a PR"), isitfree.FREE)

    def test_open_pull_request_with_a_similar_title_asks_for_a_check(self):
        report = issue(title="Editing a long WebSocket text message can corrupt characters")
        fix = {"url": "p/1", "title": "Keep multi-byte characters intact when fragmenting WebSocket messages"}
        other = {"url": "p/2", "title": "Fix a crash when reading a WebSocket frame"}
        self.assertEqual(isitfree.verdict(report, [fix])[0], isitfree.CHECK)
        self.assertEqual(isitfree.verdict(report, [other])[0], isitfree.FREE)


class Input(unittest.TestCase):
    def test_accepted_forms(self):
        self.assertEqual(isitfree.parse("a/b#7"), ("a", "b", 7))
        self.assertEqual(isitfree.parse("https://github.com/a/b.js/issues/7"), ("a", "b.js", 7))
        self.assertEqual(isitfree.parse("a/b"), ("a", "b", None))

    def test_rejects_anything_else(self):
        for bad in ("a", "a/b/c", "a/b#x", "a b/c", "@file/x"):
            with self.assertRaises(ValueError):
                isitfree.parse(bad)

    def test_control_characters_cannot_reach_the_terminal(self):
        self.assertNotIn("\x1b", isitfree.clean("\x1b[2Jboo"))


if __name__ == "__main__":
    unittest.main()
