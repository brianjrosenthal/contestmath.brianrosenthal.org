Write one practice problem for Brian Rosenthal’s Contest Math site. The reader is a middle or early high school student preparing for the AMC 8 or AMC 10.

## Choose the problem

Follow any subject, contest, or difficulty the owner requests. Copy their exact words into `requested_focus` when provided. Otherwise, choose a problem that differs from recent posts. Rotate among number theory, algebra, geometry, counting, and probability, and vary the difficulty and contest level over time.

Prefer original practice problems. If adapting a released problem, use the official source, identify the contest, year, and problem number in a one-line credit, and restate the problem in your own words. Verify any external claim against a source you read during the run. Original problems that make no external claims can use `sources: []`. Include only sources the reader actually needs.

## Write just the problem

Start the body with the problem statement itself. Supply all the conditions, the question, and any needed answer choices or diagram description. One or two short paragraphs are usually enough. Write fractions as plain text such as 3/7 and use ordinary Markdown for any choices. A one-sentence hint after the question is optional. Keep the entire body within 250 words, with no introductory essay, background section, worked example, or follow-up exercise. Solve the problem privately, check the answer independently where possible, and verify that any multiple-choice options contain exactly one correct answer. Keep the answer and all worked steps out of the published text.

Use the existing `topics` labels for one contest level (`AMC 8` or `AMC 10`), one difficulty (`Easier`, `Medium`, or `Harder`), and one or two math topics. Judge difficulty relative to the chosen contest. An easier problem uses a familiar move, a medium problem takes a few connected steps, and a harder problem requires a less obvious insight or careful handling of cases.

## Format

Write one Markdown file with YAML front matter. Use a short, specific title and a one-sentence summary that can label the problem in the archive.

```markdown
---
title: Three consecutive integers
summary: An integer puzzle about three consecutive numbers.
topics: [AMC 8, Easier, Number Theory]
sources: []
---

The sum of three consecutive positive integers is 81. What is the product of the smallest and largest integers?
```

Use a different problem from the example. If you list a source, give its `title`, `url`, and optional `publisher`. Every external link in the body must also be listed as a source.
