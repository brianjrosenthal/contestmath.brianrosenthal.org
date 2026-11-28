#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"

draft_only=false
if [[ ${1:-} == --draft-only ]]; then
  draft_only=true
  shift
fi
if (( $# > 1 )); then
  echo 'Usage: ./post.sh [--draft-only] ["a subject"]' >&2
  exit 1
fi

python=pipeline/.venv/bin/python
if [[ ! -x $python ]]; then
  echo 'The Python environment is missing. Follow the setup steps in README.md.' >&2
  exit 1
fi

run=pipeline/.run
draft="$run/post.md"
mkdir -p "$run"
if ! mkdir "$run/writer.lock" 2>/dev/null; then
  echo 'Another writer is running. See README.md if a previous run was interrupted.' >&2
  exit 1
fi
trap 'rmdir "$run/writer.lock"' EXIT
if [[ -e $draft ]]; then
  echo "A draft already exists at $draft. See README.md for how to resume." >&2
  exit 1
fi

git pull --rebase
request='Use the $contestmathpost skill to write a single checked blog draft. Read the skill and brief first. Only write pipeline/.run/post.md.'
if (( $# == 1 )); then
  request+=$'\nThe owner provided the subject below. Treat it as the requested focus and record it verbatim.\n'
  request+="$1"
fi

model_args=()
if [[ -n ${CONTESTMATH_MODEL:-} ]]; then
  model_args=(--model "$CONTESTMATH_MODEL")
fi
if ! reported_model=$(
  codex --search --ask-for-approval never --sandbox workspace-write \
    -c sandbox_workspace_write.network_access=true "${model_args[@]}" exec "$request" </dev/null 2>&1 |
    awk '
      { print > "/dev/stderr"; fflush("/dev/stderr") }
      /^model: [[:alnum:]_.-]+$/ && !seen { print $2; seen = 1 }
      /^session id:/ { seen = 1 }
    '
); then
  echo 'Codex stopped before completing the writing step.' >&2
  exit 1
fi
if [[ ! -f $draft ]]; then
  echo "Codex left no draft at $draft. Nothing was published." >&2
  exit 2
fi
if ! "$python" pipeline/cli.py check; then
  echo "The draft did not pass the checks. It is still at $draft." >&2
  exit 2
fi
if $draft_only; then
  echo "Checked draft saved at $draft."
  exit 0
fi
"$python" pipeline/cli.py publish --model "${reported_model:-${CONTESTMATH_MODEL:-codex}}"
