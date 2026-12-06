# Security Review Prompts for AI Coding Agents

120 copy-paste prompts for Claude Code, Cursor, ChatGPT, Codex, Gemini.
Placeholders: `<CODE>` paste code · `<DIFF>` paste diff · `<FILE>` path ·
`<REPO>` repo description · `<ENDPOINT>` route · `<PROMPT>` your system prompt.

Usage: start with category 1 for any PR, then pull the matching categories for
what the change touches. Pair with `AGENTS.md` in your repo root for standing
rules.

---

## 1 · Pull-request & diff review (start here)

1. Review `<DIFF>` as a hostile attacker. List every security issue by severity
   (Critical/High/Medium/Low), each with the exact line and a concrete fix.
2. What does `<DIFF>` change about authentication, authorization, or data
   exposure? If nothing, state how you verified that.
3. Find every place `<DIFF>` introduces a new trust boundary (user input,
   external API, file, message queue) and check each is validated and authorized.
4. Which existing security checks in `<REPO>` could `<DIFF>` silently bypass?
   Trace the call paths, don't just grep.
5. Does `<DIFF>` alter error handling such that internal details (paths, stack
   traces, SQL, keys) could now reach the client or logs?
6. Identify every new outbound network call in `<DIFF>` (fetch/axios/requests/
   SDK). For each: can a user influence the URL, and is it SSRF-safe?
7. Review `<DIFF>` for TOCTOU issues: checks and use of a resource that another
   request/thread could change in between.
8. Does `<DIFF>` move data between privilege levels (public→auth, auth→admin,
   server→client) without a corresponding check?
9. List every assumption `<DIFF>` makes about the client (field presence, role,
   ownership, order of operations) that must be re-verified server-side.
10. Give me a regression test for each security issue you found in `<DIFF>` —
    tests that fail before the fix and pass after.

## 2 · Secrets & configuration

11. Scan `<CODE>` for anything that looks like a credential (keys, tokens,
    passwords, connection strings, JWT secrets). Report locations only — never
    echo the values.
12. Audit `<FILE>` for secrets that would leak through `docker history`, CI
    logs, error messages, or client bundles — and say exactly which layer each
    would leak through.
13. Which environment variables does `<REPO>` require, and which of them are
    security-critical? Produce a `.env.example` with dummy values and comments
    marking which ones must differ per environment.
14. Is any secret used in `<CODE>` hard-coded in a path an attacker can read
    (frontend bundle, test fixture, migration, mobile APK, example config)?
15. How does `<REPO>` generate its secrets (session IDs, reset tokens, API
    keys)? Flag any use of `Math.random`, `uuid v1`, timestamps, or other
    predictable generators.
16. Review how `<CODE>` redacts sensitive values in logs and errors. Does it
    fail open (log everything) on a redaction error?
17. Where are encryption keys stored in `<REPO>`'s design, and what is the
    rotation procedure? If there isn't one, write it.
18. Does any config toggle disable TLS verification, signature checks, or auth
    in a way that could reach production? Trace how config is loaded per env.
19. Check `<REPO>` for secrets committed in git history, not just HEAD. Which
    files, and what is the rotation checklist after cleanup?
20. Write a pre-commit hook that blocks the exact secret patterns found in
    `<REPO>` (gitleaks config or equivalent), tuned to minimize false positives.

## 3 · Injection & input validation

21. For `<CODE>`: map every input (HTTP, file, queue, LLM, env, git) to its
    sink (SQL, shell, HTML, URL, path, template, deserializer). Flag any path
    where input reaches a sink without context-appropriate encoding.
22. Is the SQL in `<CODE>` parameterized everywhere? Show every string-built
    query and rewrite it with bound parameters.
23. Find command execution in `<CODE>` (`exec`, `system`, `popen`, `spawn`
    with `shell:true`, backticks). For each: which input can reach argv, and
    how do you prove no shell metacharacter injection?
24. `<ENDPOINT>` accepts `<CODE>`. Write the validation layer: schema, size
    caps, allowlist regexes with anchors, and rejection responses.
25. Does `<CODE>` use `innerHTML`/`dangerouslySetInnerHTML`/`v-html`/`|safe`/
    `Markup`? For each, trace where the content originates and either escape it
    or justify the sanitizer with a bypass test.
26. Review `<CODE>`'s deserialization. Could an attacker craft a payload
    (`pickle`, `unserialize`, `yaml.load`, `Marshal`, prototype pollution via
    `__proto__`/`constructor`) that executes code or pollutes state?
27. Path traversal: follow every user-influenced path in `<CODE>` through
    `open`, `read`, `write`, `sendFile`. Show the canonicalization check that
    keeps it inside the root — and a payload (`../`, encoded `..%2f`, absolute,
    symlink, `\..\`) that would have beaten a naive check.
28. Regex denial of service: find backtracking-prone patterns in `<CODE>`
    (nested quantifiers) reachable from user input; rewrite them or bound the
    input length.
29. Log injection: which fields in `<CODE>` are attacker-controlled and written
    to logs? Show how newline/ANSI/control characters could forge log entries
    and how to encode them.
30. XML/CSV/SVG parsing in `<CODE>`: is XXE disabled, is entity expansion
    capped, is CSV formula injection (`=`, `+`, `-`, `@`) neutralized on export?

## 4 · Authentication & authorization

31. List every route in `<REPO>` and its protection: public, session, token,
    role. Produce a table and flag anything missing a check — including
    routes added indirectly (middleware, catch-all, RPC).
32. For `<CODE>` login: check rate limiting, lockout/backoff, constant-time
    comparison, generic error messages, and whether usernames are enumerable.
33. Object-level authorization (IDOR): pick 5 handlers in `<REPO>` that load by
    ID. For each, show the ownership/tenant check — or the exploit.
34. Does `<CODE>` trust any client-supplied identity (JWT claims without
    verification, `X-User-Id`, body `role`, hidden form fields)? Rewrite to
    derive identity server-side only.
35. Session lifecycle in `<REPO>`: where are sessions created, rotated
    (login? privilege change?), invalidated (logout? password change?), and
    expired (idle + absolute TTL)? List gaps.
36. Privilege escalation: find every place `<CODE>` changes or caches a user's
    role/permissions. Can a user influence it (mass assignment, stale cache,
    race between check and use)?
37. Password storage in `<REPO>`: algorithm, work factor, salt, pepper
    handling, and comparison timing. Rewrite anything below Argon2id/bcrypt-12.
38. Multi-tenant isolation in `<CODE>`: how is tenant scope enforced — per
    query filter, middleware, row-level security? Give one crafted request that
    would cross tenants if the filter were removed, and prove it's blocked.
39. Password reset / magic link flow in `<REPO>`: token entropy, TTL, single-
    use enforcement, safe vs. unsafe dereference of the return URL. List flaws.
40. Write an authorization test matrix for `<ENDPOINT>`: {anonymous, owner,
    other user, admin} × {GET, POST, PUT, DELETE} with expected status codes.

## 5 · Cryptography & tokens

41. Audit `<CODE>`'s crypto: algorithms, key sizes, IV/nonce reuse, mode of
    operation, authentication (GCM/HMAC). List anything non-standard or
    homegrown.
42. JWT handling in `<REPO>`: algorithm allowlist (reject `none`, reject
    algorithm confusion HS↔RS), key source, `exp`/`nbf`/`iss`/`aud` validation,
    TTL. Show the forged-token attack each missing check enables.
43. Where does `<CODE>` use randomness? Classify each use: security-critical
    (tokens, keys, nonces) vs cosmetic, and fix every security-critical use of
    weak generators.
44. How are passwords/tokens compared in `<CODE>`? Replace any `==`/`===`/
    `strcmp` on secrets with constant-time comparison and explain the timing
    attack it prevents.
45. Cookie flags for `<REPO>`'s session cookie: `Secure`, `HttpOnly`,
    `SameSite`, domain/path scope, and whether it can be set over plain HTTP.
46. Is HTTPS enforced end-to-end (redirect, HSTS header with long max-age,
    no mixed content)? List every HTTP-only URL or header downgrade.
47. Review `<CODE>`'s encryption-at-rest approach. Is the nonce/IV unique per
    encryption, is ciphertext authenticated before decryption (avoid padding
    oracles), and where is the key relative to the data?
48. API key lifecycle in `<REPO>`: issuance, storage (hashed?), scoping,
    rotation, revocation. Flag keys with unbounded scope or no expiry.
49. Find every use of a deprecated/broken primitive in `<CODE>` (MD5/SHA1 for
    security, ECB, DES, RC4, PKCS1v1.5 padding in new code) and rewrite with a
    modern equivalent.
50. Rate-limit and replay protection for `<ENDPOINT>`: nonce/timestamp
    validation, window size, storage. Show a replay attack if absent.

## 6 · Dependencies & supply chain

51. List `<REPO>`'s direct dependencies with latest-release age, weekly downloads
    or stars, open critical CVEs, and license. Flag: unmaintained (>18 months),
    typosquat-risk names, permissive-install-script packages, non-OSI licenses.
52. What does `<DIFF>`'s new dependency actually do? Is there a stdlib or
    existing-dependency alternative? If kept, what is its install-script
    (`preinstall/postinstall`) doing?
53. Are lockfiles committed and enforced in CI for every ecosystem in `<REPO>`
    (npm/pip/cargo/go)? Show the CI step that fails on drift.
54. Pinning review: find every GitHub Action referenced by tag or branch in
    `<REPO>` and rewrite with the full commit SHA + version comment.
55. Run a mental SBOM for `<REPO>`: transitive deps with native binaries or
    network calls at import time. Which are the top 3 risk and why?
56. Does `<REPO>` build artifacts from source (or verify signatures/provenance)?
    What stops a compromised registry package from entering a release?
57. Review `<CODE>`'s use of `eval`/dynamic import/require of user-influenced
    module names — is there a path to loading an attacker's code?
58. Fork/PR policy: could a malicious PR modify CI to exfiltrate secrets? Map
    the `pull_request_target` / workflow_run / self-hosted-runner exposures in
    `<REPO>`.
59. For each pinned version in `<REPO>` that has a known CVE with a fix:
    give the upgrade command, the breaking-change risk, and the test to run.
60. Write a weekly dependency-audit workflow (osv-scanner or native audit)
    for `<REPO>` that fails on HIGH/CRITICAL with fixes available and opens an
    issue otherwise.

## 7 · CI/CD & GitHub Actions

61. Audit `.github/workflows/*` in `<REPO>`: permissions per job, secret
    exposure to untrusted code, script injection via `${{ github.event.* }}`
    into `run:` blocks. Show each exploit and the fix.
62. Which workflows in `<REPO>` check out PR head and then run it with access
    to secrets? Redesign to be safe (no secrets on `pull_request` from forks).
63. `run:` blocks in `<REPO>` that interpolate attacker-controllable context
    (branch name, PR title, issue body, commit message) — show the injection
    payload and the fix (env var indirection).
64. Release pipeline in `<REPO>`: who can trigger it, from what ref, with what
    credentials? List the steps needed to make it tag-only + provenance-signed.
65. Artifact handling: are workflow artifacts (coverage, builds) accessible to
    fork PRs, and do any contain secrets or PII?
66. Self-hosted runners in `<REPO>`: are they ever used for untrusted PRs?
    What is the blast radius of a runner compromise (cached credentials, SSH
    keys, docker socket)?
67. OIDC cloud credential usage in `<REPO>`: is the trust policy scoped to one
    repo + environment + branch, or can any workflow assume the role?
68. Caching in `<REPO>`'s CI: can a PR poison a cache key consumed by a
    privileged job (cache poisoning → code execution on release)?
69. Branch protection reality check for `<REPO>`: required reviews, required
    status checks, signed commits, admin bypass list, and who can merge to
    main. Flag self-approval and stale-branch bypasses.
70. Write a minimal, hardened workflow template for `<REPO>`: top-level
    `permissions: read-all`, SHA-pinned actions, no untrusted interpolation,
    timeout minutes, concurrency group.

## 8 · Containers & IaC

71. Review `<FILE>` (Dockerfile): base image pinning, non-root user, layer
    secrets, shell in final stage, capability drops, and a hardened rewrite.
72. What can an attacker who achieves RCE inside `<REPO>`'s container do?
    List reachable resources (env secrets, metadata service, docker.sock,
    sibling containers, host mounts) and the hardening that blocks each.
73. Scan the compose/k8s manifests in `<REPO>` for: privileged pods, host
    network/PID, wildcard RBAC, default service accounts, unmounted secrets
    with literals, and missing network policies. Fix each.
74. Terraform/CloudFormation in `<REPO>`: public exposure (0.0.0.0/0, public
    buckets, open security groups), IAM wildcard, unencrypted stores, missing
    logging. Output a checkov-style findings list with fixes.
75. Image supply chain: for each image `<REPO>` pulls, is it pinned by digest?
    Which have running services as root or shells in the final layer?
76. Secret handling in containers: how does a secret reach the running
    container, who can read it (`docker inspect`, k8s secrets base64 ≠
    encrypted), and what is the better path (files, CSI, OIDC)?
77. Runtime posture: does `<REPO>`'s deployment set `readOnlyRootFilesystem`,
    `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, seccomp?
    Add what's missing.
78. Log/monitoring for `<REPO>`'s infra: which events (auth failures, IAM
    changes, public-bucket ACL changes, failed console logins) are unmonitored?
79. Network reachability: draw the path from the public internet to
    `<ENDPOINT>` through `<REPO>`'s infra and mark every place a WAF, rate
    limit, or private subnet should exist but doesn't.
80. Disaster response: for `<REPO>`'s data store, what is the RPO/RTO, is
    backup encryption + restore-tested, and who can delete all backups?

## 9 · Web platform (headers, CORS, CSRF, SSRF)

81. List the security headers currently returned by `<REPO>` vs the required
    set (CSP, nosniff, frame-ancestors/XFO, Referrer-Policy, Permissions-
    Policy, HSTS). Produce the exact config (nginx/Express/Next) to add missing.
82. CSP for `<REPO>`: derive a policy from the actual script/style sources in
    use. Explain every directive and which unsafe allowance must be removed
    first, with the code change that allows it.
83. CORS config in `<CODE>`: enumerate allowed origins, methods, headers,
    credentials. Show the request that exploits any wildcard, null-origin, or
    reflected-origin bug.
84. CSRF: for each state-changing cookie-authenticated route in `<REPO>`, what
    is the defense (token, SameSite, custom header, double-submit)? Flag gaps
    and write the middleware fix.
85. SSRF review of `<CODE>`'s URL-fetching features: scheme allowlist, DNS
    resolution + private-range blocking, redirect handling, size/time caps.
    Give payloads (169.254.169.254, `[::1]`, decimal IP, DNS rebinding) and
    show which would succeed today.
86. Open redirect in `<REPO>`: find every redirect that reads a URL param or
    header. Show the OAuth-phishing exploit and the allowlist fix.
87. WebSocket/SSE endpoints in `<REPO>`: origin validation, auth on upgrade,
    message-size and rate caps. What stops a hostile site from driving them?
88. `<ENDPOINT>` returns user-generated content. Define the exact response
    headers (CSP sandbox, nosniff, disposition, content-type) that prevent it
    from executing as your origin.
89. Clickjacking: which pages in `<REPO>` embed or can be framed, and what is
    the frame-ancestors policy per route?
90. DNS/subdomain takeover review for `<REPO>`: enumerate CNAMEs/dangling
    resources (old buckets, disabled services) an attacker could claim.

## 10 · Files, logging & data handling

91. Trace every file upload in `<REPO>`: type validation (magic bytes), size
    caps, name sanitization, storage location, serving headers, and antivirus
    step. Flag any path where the file is served from the app origin.
92. Path traversal sweep of `<REPO>`: every `open/read/write/sendFile` with a
    variable path, the canonicalization check, and a bypass payload for each
    missing check.
93. PII map for `<REPO>`: what personal data is collected, where it flows,
    retention period, export/delete path (GDPR), and what is logged by mistake.
94. Log review: which log lines in `<CODE>` include request bodies, auth
    headers, emails, or IPs? Propose the redaction policy and implement it.
95. Error handling: pick 3 thrown/returned errors in `<REPO>` reachable by
    users. Do any leak stack traces, SQL, file paths, or internal hostnames?
    Rewrite the responses.
96. Data export/import features in `<REPO>`: CSV formula injection on export,
    zip-slip on import, decompression bombs, and row-count caps.
97. Rate limiting map for `<REPO>`: which endpoints are unlimited and what
    does each enable (credential stuffing, enumeration, mail bombing, quota
    theft)? Propose limits per route.
98. Cache poisoning/review: can an attacker's unkeyed header or path make
    `<REPO>`'s CDN/cache serve their content to others? List unkeyed inputs.
99. Backup & deletion reality in `<REPO>`: are backups encrypted, access-
    controlled, and does "delete user" actually reach backups within a stated
    window?
100. Audit retention: for `<REPO>`'s security-relevant events (logins, role
     changes, exports, key use), what is kept, where, for how long, and can a
     malicious admin tamper with it?

## 11 · AI / LLM feature review

101. For `<PROMPT>`: identify every place untrusted content (user message,
     RAG document, web page, file, email) enters the context, and propose the
     delimiter + instruction-isolation scheme that prevents it from overriding
     your rules.
102. Prompt-injection red team for `<PROMPT>`: produce 10 injection payloads
     (role override, "ignore previous instructions", hidden HTML/whitespace
     instructions, translation attacks, payload-in-CSV) and the system-side
     defense for each.
103. Which tools does the agent in `<CODE>` expose to the model? For each:
     least-privilege scope, allowlist, confirmation gate for destructive or
     outward-facing actions, and audit logging. Flag any tool that can read
     secrets, execute shell, or send network requests without a gate.
104. Data exfil paths in `<CODE>`'s AI feature: can model output (or an
     injected document) cause a request to an attacker URL carrying context
     data? Show the path and the fix (egress allowlist, no interpolated URLs).
105. Model output handling in `<CODE>`: where does output reach SQL, shell,
     HTML, files, or PRs? Add the validation/escaping layer for each sink.
106. Secrets in context: which secrets could enter the prompt (env, connected
     tools, fetched docs)? Redesign so none do; if unavoidable, show the
     redaction step.
107. Budgets for `<CODE>`'s agent loop: token cap, cost cap, iteration cap,
     wall-clock timeout, and what happens on breach (fail closed, notify).
108. RAG pipeline in `<REPO>`: are retrieved documents treated as untrusted?
     Can a poisoned document (in a public source you index) inject instructions?
     Propose source trust tiers + filtering.
109. Eval for security: write 10 test cases that assert the agent in `<CODE>`
     refuses dangerous requests (delete prod, exfiltrate keys, disable auth)
     and stays within its tool allowlist.
110. Multi-tenant AI isolation in `<REPO>`: can tenant A's conversation,
     memory, or retrieved context influence tenant B's outputs? Trace the
     isolation points.

## 12 · Incident response & triage

111. I suspect `<CODE>` leaked a credential. Give me the 10-minute triage
     plan: what to check (logs, history, usage), who to notify, and the
     rotation order — in checklist form.
112. A stranger reported a vulnerability in `<REPO>` with `<CODE>` as proof.
     Classify severity (CVSS-style reasoning), confirm reachability, and list
     the immediate containment steps before the full fix.
113. Design the alert rules for `<REPO>`: 5 highest-signal detections (auth
     anomalies, data access spikes, egress to new hosts, permission changes,
     admin actions) with thresholds and false-positive notes.
114. Post-incident: given `<CODE>` (the vulnerable change) and the incident
     timeline, write the blameless RCA: root cause, contributing factors,
     detection gap, and 5 corrective actions with owners and deadlines.
115. Threat model `<ENDPOINT>` with STRIDE. Output: assets, entry points,
     threats per STRIDE category, existing controls, and ranked gaps.
116. An attacker has `<session cookie>` from an XSS in `<REPO>`. What is the
     blast radius (what can they do, read, change), and the ordered response
     (revoke, invalidate, re-auth affected users)?
117. Ransomware/destructive scenario for `<REPO>`'s infra: what is encrypted
     or destroyable, what is the recovery order, and what single control most
     reduces impact?
118. Supply-chain compromise alert: a dependency in `<REPO>` shipped malware
     today. Give the response checklist: identify installed versions/containers,
     contain, rotate, purge caches, verify artifacts, communicate.
119. Write the customer-facing incident notice for a breach of `<REPO>` data:
     what happened, what data, what we're doing, what users should do — honest,
     no minimizing, no speculation.
120. Purple-team exercise for `<REPO>`: 10 concrete attacks (from the
     categories above) to run against staging, each with steps, expected
     result, and the control that should stop it.

---

*Baranavi Secure AI Coding Agent Kit · built for use with AGENTS.md in the
same package · https://baranavi-security-tools.vercel.app/*
