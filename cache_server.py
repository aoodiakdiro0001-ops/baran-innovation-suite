#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cache_server.py — local caching proxy server (Baran Innovation Suite).

Rule #2 of the operator's standing orders: a local cache server that speeds up
publishing, verification and research fetches by caching HTTP GET responses on
disk with a TTL, so repeated scans never hit the network twice.

- Listens on 127.0.0.1 only (never exposed).
- Disk cache lives in ./local-cache/ (gitignored via the `local-*` rule).
- stdlib only, no dependencies.

Usage:
    python cache_server.py serve [--port 8787] [--host 127.0.0.1]
    python cache_server.py clear
    python cache_server.py stats

Client usage:
    GET http://127.0.0.1:8787/fetch?url=<url-encoded>&ttl=<seconds>
    GET http://127.0.0.1:8787/stats
    GET http://127.0.0.1:8787/clear

Author: Baran Avisat <Baranavisat@gmail.com>
License: MIT
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import ssl
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# --- TLS: use certifi's CA bundle when available (Windows Python ships no
# default CA file, which otherwise breaks every HTTPS fetch with
# CERTIFICATE_VERIFY_FAILED). Falls back to the system default context.
try:
    import certifi  # type: ignore
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:  # noqa: BLE001
    SSL_CTX = ssl.create_default_context()

CACHE_DIR = Path(__file__).resolve().parent / "local-cache"
DEFAULT_TTL = 300          # seconds
DEFAULT_PORT = 8787
DEFAULT_HOST = "127.0.0.1"
MAX_BODY = 20_000_000      # 20 MB cap per cached response
BLOCKED_HOSTS = {"localhost", "127.0.0.1", "::1"}  # no SSRF into the loopback


def _key(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def _paths(url: str):
    k = _key(url)
    return CACHE_DIR / (k + ".body"), CACHE_DIR / (k + ".meta.json")


def cache_get(url: str, ttl: int = DEFAULT_TTL):
    """Return (body_bytes, meta_dict) on fresh hit, else None."""
    body_p, meta_p = _paths(url)
    if not (body_p.exists() and meta_p.exists()):
        return None
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        age = time.time() - meta.get("stored_at", 0)
        if age > ttl:
            return None
        return body_p.read_bytes(), meta
    except (OSError, json.JSONDecodeError, ValueError):
        return None


def cache_put(url: str, body: bytes, meta: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    body_p, meta_p = _paths(url)
    meta = dict(meta)
    meta.update({"url": url, "stored_at": time.time(), "size": len(body)})
    tmp = body_p.with_suffix(".tmp")
    tmp.write_bytes(body)
    tmp.replace(body_p)
    meta_p.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")


def fetch(url: str, timeout: int = 45) -> tuple[bytes, dict]:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("only http/https are supported")
    if parsed.hostname in BLOCKED_HOSTS:
        raise ValueError("loopback targets are not proxied")
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (BaranCache/1.0)",
        "Accept-Encoding": "identity",
    })
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        body = resp.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            body = body[:MAX_BODY]
        meta = {"status": resp.status,
                "content_type": resp.headers.get("Content-Type", ""),
                "final_url": resp.geturl()}
        return body, meta


class Handler(BaseHTTPRequestHandler):
    server_version = "BaranCache/1.0"

    def log_message(self, fmt, *args):  # quiet by default
        if os.environ.get("CACHE_VERBOSE"):
            super().log_message(fmt, *args)

    def _send(self, code: int, body: bytes, ctype: str = "application/json",
              headers: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/stats":
            files = list(CACHE_DIR.glob("*.meta.json")) if CACHE_DIR.exists() else []
            total = sum(f.stat().st_size for f in files) if files else 0
            bodies = list(CACHE_DIR.glob("*.body")) if CACHE_DIR.exists() else []
            total += sum(f.stat().st_size for f in bodies)
            payload = {"entries": len(files), "bytes": total,
                       "dir": str(CACHE_DIR), "hits": getattr(self.server, "hits", 0),
                       "misses": getattr(self.server, "misses", 0)}
            self._send(200, json.dumps(payload).encode())
            return

        if parsed.path == "/clear":
            n = 0
            if CACHE_DIR.exists():
                for f in CACHE_DIR.iterdir():
                    if f.is_file():
                        f.unlink()
                        n += 1
            self._send(200, json.dumps({"cleared": n}).encode())
            return

        if parsed.path != "/fetch":
            self._send(404, json.dumps({"error": "not found"}).encode())
            return

        url = (qs.get("url") or [""])[0]
        ttl = int((qs.get("ttl") or [str(DEFAULT_TTL)])[0])
        if not url:
            self._send(400, json.dumps({"error": "missing url"}).encode())
            return

        hit = cache_get(url, ttl)
        if hit is not None:
            body, meta = hit
            self.server.hits = getattr(self.server, "hits", 0) + 1
            self._send(200, body,
                       ctype=meta.get("content_type") or "application/octet-stream",
                       headers={"X-Cache": "HIT",
                                "X-Cache-Age": str(int(time.time() - meta.get("stored_at", 0)))})
            return

        try:
            body, meta = fetch(url)
        except Exception as exc:  # network / validation errors
            self.server.misses = getattr(self.server, "misses", 0) + 1
            self._send(502, json.dumps({"error": str(exc)}).encode())
            return

        self.server.misses = getattr(self.server, "misses", 0) + 1
        try:
            cache_put(url, body, meta)
        except OSError:
            pass
        self._send(200, body,
                   ctype=meta.get("content_type") or "application/octet-stream",
                   headers={"X-Cache": "MISS"})


def serve(host: str, port: int) -> int:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    httpd = ThreadingHTTPServer((host, port), Handler)
    print("BaranCache listening on http://%s:%d (cache: %s)" % (host, port, CACHE_DIR))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="cache_server", description="Local HTTP caching proxy.")
    sub = p.add_subparsers(dest="cmd")
    ps = sub.add_parser("serve", help="run the cache server")
    ps.add_argument("--host", default=DEFAULT_HOST)
    ps.add_argument("--port", type=int, default=DEFAULT_PORT)
    sub.add_parser("clear", help="wipe the cache directory")
    sub.add_parser("stats", help="print cache statistics")
    args = p.parse_args(argv)

    if args.cmd == "clear":
        n = 0
        if CACHE_DIR.exists():
            for f in CACHE_DIR.iterdir():
                if f.is_file():
                    f.unlink()
                    n += 1
        print("cleared %d files" % n)
        return 0
    if args.cmd == "stats":
        files = list(CACHE_DIR.glob("*.meta.json")) if CACHE_DIR.exists() else []
        bodies = list(CACHE_DIR.glob("*.body")) if CACHE_DIR.exists() else []
        size = sum(f.stat().st_size for f in files + bodies)
        print("entries=%d bytes=%d dir=%s" % (len(files), size, CACHE_DIR))
        return 0
    return serve(args.host, args.port)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
