#!/bin/sh
set -eu
su-exec lite python3 /app/server/app.py &
mail_pid=$!
nginx -g 'daemon off;' &
nginx_pid=$!
trap 'kill "$mail_pid" "$nginx_pid" 2>/dev/null || true' EXIT INT TERM
while kill -0 "$mail_pid" 2>/dev/null && kill -0 "$nginx_pid" 2>/dev/null; do
  sleep 2
done
exit 1
