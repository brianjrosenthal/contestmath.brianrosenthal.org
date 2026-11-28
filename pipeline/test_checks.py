import copy
import socket
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError

from cli import check_post, missing_source, parse_post


class DraftChecks(unittest.TestCase):
    def setUp(self):
        self.metadata = {
            "title": "An original contest problem",
            "summary": "An original contest practice problem that uses an unexpected way to count.",
            "topics": ["AMC 8", "Counting"],
            "sources": [
                {"title": "One", "url": "https://example.org/one"},
                {"title": "Two", "url": "https://example.org/two"},
                {"title": "Three", "url": "https://example.org/three"},
            ],
        }
        self.body = "word " * 30 + "\n\n## Hint\n\n[One](https://example.org/one)."

    def check(self, *, metadata=None, body=None, titles=()):
        return check_post(
            self.metadata if metadata is None else metadata,
            self.body if body is None else body,
            titles,
            fetch=lambda url: url.endswith("/gone"),
        )[0]

    def test_passes_with_references_and_own_site_links(self):
        body = self.body + "\n[old][ref] [home](https://contestmath.brianrosenthal.org/)\n\n[ref]: /archive/"
        self.assertEqual(self.check(body=body), [])

    def test_rejects_bad_fields(self):
        metadata = {**self.metadata, "title": "Short", "summary": "", "topics": [], "model": "unexpected"}
        problems = "\n".join(self.check(metadata=metadata))
        for text in ("Title must", "Summary must", "one to four", "Unknown front matter"):
            self.assertIn(text, problems)

    def test_rejects_short_or_long_body_and_dangerous_markup(self):
        for body in ("", "word " * 251):
            self.assertIn("1 to 250", self.check(body=body)[0])
        problems = self.check(body=self.body + "\n\n# Heading\n\n<STYLE>x</STYLE>\n")
        self.assertTrue(any("level-two" in problem for problem in problems))
        self.assertTrue(any("disallowed HTML tags: style" in problem for problem in problems))

    def test_rejects_unknown_reference_and_html_links(self):
        body = self.body + '\n\n[unlisted][id] <a href="https://example.net/html">HTML</a>\n\n[id]: https://example.net/ref'
        body += "\n\nAn unlisted URL https://example.net/bare"
        self.assertEqual(sum("missing from sources" in p for p in self.check(body=body)), 3)

    def test_detects_duplicate_title_and_missing_or_repeated_sources(self):
        metadata = copy.deepcopy(self.metadata)
        metadata["sources"][1]["url"] = "https://EXAMPLE.org/one#chapter"
        metadata["sources"][2]["url"] = "https://example.org/gone"
        problems = "\n".join(self.check(metadata=metadata, titles={"an original contest problem"}))
        for text in ("already has this title", "address listed twice", "Source not found"):
            self.assertIn(text, problems)
    def test_accepts_short_original_problem_without_sources(self):
        metadata = {**self.metadata, "summary": "Count the paths.", "sources": []}
        self.assertEqual(self.check(metadata=metadata, body="How many paths visit exactly one station?"), [])

    def test_front_matter_is_required(self):
        with self.assertRaises(ValueError):
            parse_post("No front matter.")
        self.assertEqual(parse_post('---\ntitle: Test\n---\n\n## Hint\n'), ({"title": "Test"}, "\n## Hint\n"))


class SourceChecks(unittest.TestCase):
    @patch("cli.open_url")
    def test_only_missing_sources_fail(self, fetch):
        url = "https://example.org/"
        for status, missing in [(403, False), (404, True), (410, True), (500, False)]:
            fetch.side_effect = HTTPError(url, status, "", {}, Mock())
            self.assertEqual(missing_source(url), missing)
        fetch.side_effect = URLError(socket.gaierror(socket.EAI_NONAME, "no such domain"))
        self.assertTrue(missing_source(url))
        fetch.side_effect = URLError(TimeoutError())
        self.assertFalse(missing_source(url))


if __name__ == "__main__":
    unittest.main()
