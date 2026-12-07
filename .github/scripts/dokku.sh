#!/usr/bin/env bash
set -uo pipefail

DOKKU_COMMAND="${1:?Usage: dokku.sh <command> <app> [arguments...]}"
shift

# Check if command is storage:create (doesn't take app as second arg)
if [ "$DOKKU_COMMAND" = "storage:create" ]; then
  DOKKU_APP=""
else
  DOKKU_APP="${1:?Usage: dokku.sh <command> <app> [arguments...]}"
  shift
fi

# Quote every argument for the remote shell so values containing spaces (e.g.
# docker options such as "-v /var/run/docker.sock:/var/run/docker.sock") survive
# intact instead of being word-split by the remote shell.
if [ -n "$DOKKU_APP" ]; then
  ARGS=("$DOKKU_COMMAND" "$DOKKU_APP" "$@")
else
  ARGS=("$DOKKU_COMMAND" "$@")
fi
REMOTE_CMD=$(printf '%q ' "${ARGS[@]}")
exec ssh -o StrictHostKeyChecking=no "dokku@cloudbox.chee.li" "$REMOTE_CMD" || true
