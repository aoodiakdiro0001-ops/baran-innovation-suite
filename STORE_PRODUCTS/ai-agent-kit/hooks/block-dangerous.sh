#!/usr/bin/env bash
# Baranavi Secure AI Coding Agent Kit — staged-diff guard
# Blocks commits that: (1) contain inline secret-looking literals,
# (2) weaken known security controls, (3) add dangerous commands.
# Exit 1 = block the commit, print findings.
set -euo pipefail

FAIL=0
DIFF=$(git diff --cached --unified=0 --no-color || true)
[ -z "$DIFF" ] && exit 0

# Only added lines (+) count; ignore diff headers (+++).
ADDED=$(printf '%s\n' "$DIFF" | grep -E '^\+[^+]' || true)

check() { # $1=regex  $2=message
  local hits
  hits=$(printf '%s\n' "$ADDED" | grep -Ei -- "$1" || true)
  # Exceptions: --force-with-lease is the safe form of force-push.
  hits=$(printf '%s\n' "$hits" | grep -v -- '--force-with-lease' || true)
  if [ -n "$hits" ]; then
    FAIL=1
    printf '\n[block-dangerous] %s\n' "$2"
    printf '%s\n' "$hits" | head -5 | sed 's/^/    /'
  fi
}

# 1) Secret-looking literals (high-signal patterns only)
check '(aws_secret_access_key|AKIA[0-9A-Z]{16})'                        'AWS key material in diff'
check '(ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})'              'GitHub token in diff'
check '(sk-ant-|sk-or-v1-|sk-proj-|gsk_|xoxb-|xoxp-)'                   'Provider API key in diff'
check '-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY'                  'Private key block in diff'
check "(api[_-]?key|secret|password|token)[[:space:]]*[:=][[:space:]]*[\"'][^\"']{12,}[\"']" 'Hard-coded credential assignment'

# 2) Weakening security controls
check 'verify[[:space:]]*=[[:space:]]*False|NODE_TLS_REJECT_UNAUTHORIZED[[:space:]]*=[[:space:]]*["'"'"']?0|InsecureSkipVerify:[[:space:]]*true' 'TLS verification disabled'
check 'rejectUnauthorized:[[:space:]]*false'                             'TLS verification disabled (node)'
check 'CORS_ORIGINS?["'"'"']?[[:space:]]*[:=].*\*'                       'Wildcard CORS origin'
check 'permissions:[[:space:]]*write-all'                                'Over-broad workflow permissions (use read-all + per-job write)'
check 'curl[^|]*\|[[:space:]]*(ba)?sh'                                   'curl | sh execution pattern'

# 3) Dangerous commands
check '\brm[[:space:]]+-rf[[:space:]]+(/|~|\$\{?HOME)'                   'Destructive rm -rf of root/home'
check '\bgit[[:space:]]+push\b.*--force\b'                               'Force push without --force-with-lease'
check '\bdd[[:space:]]+of=/dev/(sd|nvme)'                                'Raw disk write'

if [ "$FAIL" -ne 0 ]; then
  cat <<'MSG'

  Commit blocked by hooks/block-dangerous.sh (Baranavi Secure AI Coding Kit).
  If any finding is a false positive:
    - move the value to an env var / secret manager, or
    - adjust the pattern in hooks/block-dangerous.sh and commit that change
      with a note in the PR explaining why it is safe.
MSG
  exit 1
fi
exit 0
