#!/usr/bin/env python3
"""Read the writing brief, validate a draft, or publish it."""
import argparse
import fcntl
import re
import socket
import subprocess
import sys
import time
import unicodedata
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

import yaml
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "pipeline/.run"
DRAFT = RUN / "post.md"
POSTS = ROOT / "src/content/posts"
DOMAIN = "contestmath.brianrosenthal.org"
ZONE = ZoneInfo("America/New_York")
# Keep these fields aligned with the published schema in src/content.config.ts.
DRAFT_FIELDS = {"title", "summary", "topics", "sources", "requested_focus"}
SOURCE_FIELDS = {"title", "url", "publisher"}
MARKDOWN = MarkdownIt("commonmark", {"linkify": True}).enable(["table", "linkify"])
BLOCKED_TAGS = {"script", "iframe", "style", "object", "embed"}
WORD = re.compile(r"\b[\w]+(?:[’'-][\w]+)*\b")


def parse_post(raw):
    match = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)(.*)\Z", raw, re.S)
    if not match:
        raise ValueError("Begin the file with YAML front matter between two --- lines.")
    data = yaml.safe_load(match[1])
    if not isinstance(data, dict):
        raise ValueError("Front matter must be a mapping of field names to values.")
    return data, match[2]


class ArticleHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = set()
        self.links = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag)
        self.links.extend(
            value for name, value in attrs if name in {"href", "src"} and value
        )

    def handle_data(self, data):
        self.text.append(data)


def web_url(value):
    if not isinstance(value, str) or re.search(r"\s", value):
        return None
    try:
        parts = urlsplit("https:" + value if value.startswith("//") else value)
        if parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None:
            return None
        port = parts.port
    except ValueError:
        return None
    if (parts.scheme, port) in {("http", 80), ("https", 443)}:
        port = None
    return parts.scheme, parts.hostname, port, parts.path or "/", parts.query


def open_url(url, timeout):
    return urlopen(Request(url, headers={"User-Agent": "ContestMath/1.0"}), timeout=timeout)


def missing_source(url):
    try:
        with open_url(url, timeout=10):
            return False
    except HTTPError as error:
        error.close()
        return error.code in {404, 410}
    except URLError as error:
        return isinstance(error.reason, socket.gaierror) and error.reason.errno in {
            socket.EAI_NONAME, getattr(socket, "EAI_NODATA", socket.EAI_NONAME)
        }
    except (OSError, ValueError):
        return False


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def check_post(data, body, previous_titles, fetch=missing_source):
    problems = []
    unknown = data.keys() - DRAFT_FIELDS
    if unknown:
        problems.append("Unknown front matter fields: " + ", ".join(sorted(map(str, unknown))))

    for field, low, high in (("title", 10, 110), ("summary", 1, 320)):
        value = data.get(field)
        if not nonempty(value) or not low <= len(value) <= high:
            problems.append(f"{field.capitalize()} must be {low} to {high} characters.")
    title = data.get("title")
    if isinstance(title, str) and title.strip().casefold() in previous_titles:
        problems.append("An earlier post already has this title.")
    topics = data.get("topics")
    if not isinstance(topics, list) or not 1 <= len(topics) <= 4 or not all(map(nonempty, topics)):
        problems.append("List one to four nonempty topic labels.")
    if "requested_focus" in data and not isinstance(data["requested_focus"], str):
        problems.append("requested_focus must be text.")

    article = ArticleHTML()
    article.feed(MARKDOWN.render(body))
    article.close()
    word_count = len(WORD.findall(" ".join(article.text)))
    if not 1 <= word_count <= 250:
        problems.append(f"The problem must contain 1 to 250 words. It has {word_count}.")
    if "h1" in article.tags:
        problems.append("Use level-two headings or lower in the article.")
    blocked = article.tags & BLOCKED_TAGS
    if blocked:
        problems.append("Remove disallowed HTML tags: " + ", ".join(sorted(blocked)))

    sources = data.get("sources")
    if not isinstance(sources, list):
        problems.append("Sources must be a list. Use [] for a problem with no sources.")
    source_urls = {}
    for index, source in enumerate(sources if isinstance(sources, list) else [], 1):
        if not isinstance(source, dict) or source.keys() - SOURCE_FIELDS:
            problems.append(f"Source {index} must contain only title, url, and optional publisher.")
            continue
        if not nonempty(source.get("title")) or ("publisher" in source and not nonempty(source["publisher"])):
            problems.append(f"Source {index} needs a title and any supplied publisher must be nonempty.")
        address = source.get("url")
        key = web_url(address)
        if not key or address.startswith("//"):
            problems.append(f"Source {index} needs a valid http or https address.")
        elif key in source_urls:
            problems.append(f"Source address listed twice: {address}")
        else:
            source_urls[key] = address

    for link in dict.fromkeys(article.links):
        key = web_url(link)
        if key and key[1] != DOMAIN and key not in source_urls:
            problems.append(f"Article link is missing from sources: {link}")
    for address in source_urls.values():
        if fetch(address):
            problems.append(f"Source not found: {address}")
    return problems, word_count


def published_posts():
    posts = [parse_post(path.read_text()) for path in POSTS.rglob("*.md")]
    return sorted(posts, key=lambda post: datetime.fromisoformat(post[0]["timestamp"]), reverse=True)


def post_url(data):
    return f"https://{DOMAIN}/{data['date'].replace('-', '/')}/{data['slug']}/"


def brief():
    print((ROOT / "pipeline/prompt.md").read_text())
    print(f"Current local date and time: {datetime.now(ZONE).isoformat()} ({ZONE.key})")
    print(f"Write the draft only to {DRAFT.relative_to(ROOT)}. Create its parent directory if necessary.")
    posts = published_posts()
    if not posts:
        print("\nNo posts have been published yet.")
    for index, (data, body) in enumerate(posts[:15]):
        print(f"\n{data['date']} | {data['title']} | {post_url(data)}")
        print(f"Topics: {', '.join(data['topics'])}\nSummary: {data['summary']}")
        if "requested_focus" in data:
            print(f"Requested subject: {data['requested_focus']}")
        if index < 3:
            print(body.strip())
        else:
            tokens = MARKDOWN.parse(body)
            headings = [tokens[i + 1].content for i, token in enumerate(tokens) if token.type == "heading_open"]
            print("Section headings: " + (" | ".join(headings) or "(none)"))
    return 0


def command(*args, capture=False):
    return subprocess.run(args, cwd=ROOT, text=True, check=True, capture_output=capture).stdout


def pending_post(data, body):
    paths = command("git", "diff-tree", "--root", "--no-commit-id", "--name-only", "--diff-filter=AM", "-r",
                    "HEAD", "--", "src/content/posts", capture=True).splitlines()
    for path in paths:
        if not path.endswith(".md"):
            continue
        saved, saved_body = parse_post(command("git", "show", f"HEAD:{path}", capture=True))
        if saved_body == body and {key: saved[key] for key in DRAFT_FIELDS & saved.keys()} == data:
            return saved
    return None


def wait_for_site(url):
    deadline = time.monotonic() + 300
    while (remaining := deadline - time.monotonic()) > 0:
        try:
            with open_url(url, timeout=min(10, remaining)) as response:
                if 200 <= response.status < 300:
                    print(url)
                    return
        except (URLError, OSError):
            pass
        time.sleep(min(10, max(0, deadline - time.monotonic())))
    print(f"{url} (pushed to GitHub, deployment has not been verified yet)")


def validate(draft=None, existing=None):
    try:
        data, body = draft if draft is not None else parse_post(DRAFT.read_text())
        posts = published_posts()
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"Problems:\n- {error}", file=sys.stderr)
        return None
    titles = {post["title"].strip().casefold() for post, _ in posts if post != existing}
    problems, word_count = check_post(data, body, titles)
    if problems:
        print("Problems:\n" + "\n".join(f"- {problem}" for problem in problems), file=sys.stderr)
        return None
    return data, body, word_count


def save_post(data, body, model, word_count):
    if command("git", "status", "--porcelain", "--untracked-files=no", capture=True):
        raise ValueError("Commit or set aside your tracked changes before publishing.")
    now = datetime.now(ZONE)
    title = data["title"]
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")[:90].rstrip("-")
    identifier = now.strftime("%Y-%m-%d-%H%M")
    data = {
        **data, "id": identifier, "slug": slug or f"problem-{now:%H%M}",
        "date": now.date().isoformat(), "timestamp": now.isoformat(timespec="seconds"),
        "model": model, "word_count": word_count,
    }
    if any(post_url(post) == post_url(data) for post, _ in published_posts()):
        data["slug"] += f"-{now:%H%M}"
    destination = POSTS / f"{now:%Y/%m}/{identifier}-{data['slug']}.md"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x") as output:
        output.write(f"---\n{yaml.safe_dump(data, sort_keys=False, allow_unicode=True)}---\n{body}")
    relative = str(destination.relative_to(ROOT))
    try:
        command("npm", "run", "build")
        command("git", "add", "--", relative)
        command("git", "commit", "-m", f"Post {identifier}: {title}", "--", relative)
    except subprocess.CalledProcessError:
        command("git", "reset", "-q", "HEAD", "--", relative)
        destination.unlink()
        raise
    return data


def publish(model):
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN / "publish.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Another publish is already running.", file=sys.stderr)
            return 1
        try:
            draft = parse_post(DRAFT.read_text())
        except (OSError, ValueError, yaml.YAMLError) as error:
            print(f"Problems:\n- {error}", file=sys.stderr)
            return 2
        try:
            if command("git", "branch", "--show-current", capture=True).strip() != "main":
                raise ValueError("Switch to the main branch before publishing.")
            existing = pending_post(*draft)
            checked = validate(draft, existing)
            if checked is None:
                return 2
            data, body, word_count = checked
            if not existing:
                existing = save_post(data, body, model, word_count)
            print("Pushing the checked post to GitHub.", flush=True)
            command("git", "push", "origin", "HEAD:main")
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"Publish stopped. The draft was kept. {error}", file=sys.stderr)
            return 1
        DRAFT.unlink()
        wait_for_site(post_url(existing))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("brief")
    commands.add_parser("check")
    publisher = commands.add_parser("publish")
    publisher.add_argument("--model", required=True)
    args = parser.parse_args()
    if args.command == "brief":
        return brief()
    if args.command == "publish":
        return publish(args.model.strip() or "codex")
    if validate() is None:
        return 2
    print("Draft passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
