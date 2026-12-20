#!/usr/bin/env bash
# Print a GitHub App installation token for dtsong/tcg-scout on stdout.
#
# The Harness scrape pipeline uses it for the data release upload and the
# manifest push. The token is scoped to this one repo with contents:write and
# expires after 1 hour; a Harness Cloud stage ends within 30 minutes.
#
# Env:
#   GITHUB_APP_PRIVATE_KEY       PEM private key of the GitHub App (Harness file secret)
#   GITHUB_APP_ID                numeric App ID
#   GITHUB_APP_INSTALLATION_ID   installation ID on the dtsong account
#   GITHUB_APP_REPO              repo name to scope the token to (default: tcg-scout)
#
# Needs only bash, openssl, curl and python3, so it runs before `uv sync`.
# Usage: export GITHUB_TOKEN="$(bash scripts/github_app_token.sh)"
set -euo pipefail

: "${GITHUB_APP_PRIVATE_KEY:?GITHUB_APP_PRIVATE_KEY is not set}"
: "${GITHUB_APP_ID:?GITHUB_APP_ID is not set}"
: "${GITHUB_APP_INSTALLATION_ID:?GITHUB_APP_INSTALLATION_ID is not set}"
repo="${GITHUB_APP_REPO:-tcg-scout}"

key="$(mktemp)"
trap 'rm -f "$key"' EXIT
printf '%s\n' "$GITHUB_APP_PRIVATE_KEY" > "$key"

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

now="$(date +%s)"
# iat is backdated 60 s against clock drift; GitHub caps exp at 10 minutes.
header="$(printf '%s' '{"alg":"RS256","typ":"JWT"}' | b64url)"
payload="$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' $((now - 60)) $((now + 540)) "$GITHUB_APP_ID" | b64url)"
signature="$(printf '%s.%s' "$header" "$payload" | openssl dgst -sha256 -sign "$key" | b64url)"

response="$(
  curl -sS -X POST \
    -H "Authorization: Bearer ${header}.${payload}.${signature}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    -d "{\"repositories\":[\"${repo}\"],\"permissions\":{\"contents\":\"write\"}}" \
    "https://api.github.com/app/installations/${GITHUB_APP_INSTALLATION_ID}/access_tokens"
)"

printf '%s' "$response" | python3 -c '
import json, sys
body = json.load(sys.stdin)
if not body.get("token"):
    sys.exit("GitHub App token request failed: " + str(body.get("message", body)))
print(body["token"])
'
