# Contest Math

Brian Rosenthal’s AMC 8 and AMC 10 practice blog at [contestmath.brianrosenthal.org](https://contestmath.brianrosenthal.org/). Problems may include a hint. The writer checks the answer privately.

## Write and publish a post

From the blog folder, run:

```sh
./post.sh
./post.sh "geometry"
```

The first command lets the writer choose a topic. The second supplies a topic. Each command updates the local copy, runs Codex with web search, checks the draft, and publishes automatically if the checks pass. It prints the post URL and can wait up to five minutes for deployment.

For a writing test, use `./post.sh --draft-only "geometry"`. The draft stays in `pipeline/.run/post.md`. Move it elsewhere if you want the next run to start fresh. If a push fails after the post was committed, rerun `pipeline/.venv/bin/python pipeline/cli.py publish --model codex` to retry the push. If an interrupted run left `pipeline/.run/writer.lock`, remove that empty directory only after confirming the writer has stopped.

The model requested through the optional `CONTESTMATH_MODEL` environment variable is recorded. When the script uses Codex’s configured default, it records `codex`. Posts are dated in `America/New_York`.

## Set up a new computer

Install Git, Node 24 LTS, Python 3.10 or newer, the GitHub CLI, and Codex CLI. Sign in with `gh auth login` and `codex login`. Give your GitHub account write access to the repository and make sure Git has your name and email configured. Then run:

```sh
gh repo clone brianjrosenthal/contestmath.brianrosenthal.org
cd contestmath.brianrosenthal.org
npm ci
python3 -m venv pipeline/.venv
pipeline/.venv/bin/python -m pip install -r pipeline/requirements.txt
```

## Draft checks

The checker enforces a 10–110 character title, a 60–320 character summary, one to four topics, known metadata fields, and 500–3,000 words. The article cannot contain a level-one heading or script, iframe, style, object, or embed tags. Its title must be unique. Include at least three distinct sources and list each external web link used in the article among those sources. The checker tries each source and rejects 404, 410, and nonexistent domains. The writing prompt separately directs Codex to leave worked solutions and answers out of the post.

Run the checks and their tests with:

```sh
pipeline/.venv/bin/python pipeline/cli.py check
pipeline/.venv/bin/python -m unittest discover -s pipeline
```

## Work on the site

Run `npm run dev:sample` to preview the design with sample problems, `npm run dev` to preview published content, and `npm run build` to build the production site. Edit `pipeline/prompt.md` to change the writing instructions. GitHub Actions deploys the production build when changes are pushed to `main`.
