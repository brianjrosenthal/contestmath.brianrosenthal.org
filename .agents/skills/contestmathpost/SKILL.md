---
name: contestmathpost
description: Research a subject in AMC 8 and AMC 10 contest math and write a checked draft post for contestmath.brianrosenthal.org. Use only when asked for by name.
---

Write a post for contestmath.brianrosenthal.org, now, and leave it as a draft that passes the checks. The script that started you publishes it.

## The subject

If the request names a subject, that is the subject. It may be one word, which means that area as it bears on this blog, or a fuller request. It says where to look and what form to use if it asks for one; the angle and the conclusions are yours to decide from the evidence. Copy the subject word for word into `requested_focus`. If it overlaps a recent post, handle it the way the brief says and say what you did.

If the request names no subject, find the most interesting subject at this moment, as the brief describes.

All commands run from the repository root.

## 1. Get the briefing

```
pipeline/.venv/bin/python pipeline/cli.py brief
```

It prints your brief: what the site is for, how to choose a subject, how to research and write, today's date, the recent posts (so this one differs from them), and the file format. Read all of it and follow it.

## 2. Research and write

Do the research the brief describes, with web search and by reading the pages that matter. Verify external facts against sources you read in this session. Solve the problem privately and omit the answer and solution from the post.

Print a short note now and then on what you are looking into, starting with the subject you chose if none was given, since this takes several minutes.

Save the post to the file the brief names (`pipeline/.run/post.md`).

## 3. Check

```
pipeline/.venv/bin/python pipeline/cli.py check
```

If it prints "Problems:", fix exactly those points in the file and run it again. If a source is reported as not found, re-check its address against what you read; remove the source and any claim resting only on it if you cannot confirm it. Give up after three failed attempts, delete the draft file, and say what was still wrong.

## 4. Report

Say, briefly: the title, the article's main point in a sentence or two, and anything the owner should know (for example, why you chose this subject, how you handled an overlap with an earlier post, or that a source you wanted was unreachable).

## Limits

Change only the draft file. Do not edit published posts, the prompt or the code, and do not run git or the publish command.
