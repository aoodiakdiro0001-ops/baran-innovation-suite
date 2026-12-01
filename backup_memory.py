#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
backup_memory.py — encrypted backup of the local secret memory (.env).

Rule #3 of the operator's standing orders: the memory file that holds all keys
and data must have an encrypted backup, kept apart from its decryption key.

- Cipher   : AES-256-GCM (via the `cryptography` package)
- KDF      : PBKDF2-HMAC-SHA256, 300k iterations, random 16-byte salt
- Backup   : <repo>/local-backups/.env.enc   (gitignored via `local-*`)
- Key file : ~/.config/baran-backup/key.txt  (OUTSIDE the repository)

Usage:
    python backup_memory.py backup          # encrypt .env -> local-backups
    python backup_memory.py restore         # decrypt back into .env (verifies)
    python backup_memory.py verify          # decrypt to memory only, no write

Author: Baran Avisat <Baranavisat@gmail.com>
License: MIT
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

REPO = Path(__file__).resolve().parent
ENV_FILE = REPO / ".env"
BACKUP_DIR = REPO / "local-backups"
BACKUP_FILE = BACKUP_DIR / ".env.enc"
KEY_DIR = Path.home() / ".config" / "baran-backup"
KEY_FILE = KEY_DIR / "key.txt"
SALT_LEN, KEY_LEN, NONCE_LEN = 16, 32, 12
KDF_ITERATIONS = 300_000


def _derive(passphrase: bytes, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=KEY_LEN,
                      salt=salt, iterations=KDF_ITERATIONS)
    return kdf.derive(passphrase)


def _load_or_create_key() -> bytes:
    KEY_DIR.mkdir(parents=True, exist_ok=True)
    if KEY_FILE.exists():
        phrase = KEY_FILE.read_bytes().strip()
        if not phrase:
            raise SystemExit("empty key file: %s" % KEY_FILE)
        return phrase
    import secrets
    phrase = secrets.token_urlsafe(48).encode("utf-8")
    KEY_FILE.write_bytes(phrase)
    try:
        os.chmod(KEY_FILE, 0o600)
    except OSError:
        pass
    print("generated new passphrase key: %s" % KEY_FILE)
    return phrase


def cmd_backup() -> int:
    if not ENV_FILE.exists():
        raise SystemExit("memory file not found: %s" % ENV_FILE)
    plaintext = ENV_FILE.read_bytes()
    if not plaintext.strip():
        raise SystemExit("memory file is empty; nothing to back up")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive(_load_or_create_key(), salt)
    blob = AESGCM(key).encrypt(nonce, plaintext, b"baran-memory-v1")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    payload = b"BMEM1" + salt + nonce + blob
    tmp = BACKUP_FILE.with_suffix(".tmp")
    tmp.write_bytes(payload)
    tmp.replace(BACKUP_FILE)

    # verify the backup immediately (round-trip)
    ok = _decrypt(payload) == plaintext
    print("backup   : %s" % BACKUP_FILE)
    print("size     : %d bytes (plain %d -> enc %d)" % (len(payload), len(plaintext), len(blob)))
    print("key file : %s (kept outside the repository)" % KEY_FILE)
    print("verify   : %s" % ("ROUND-TRIP OK" if ok else "FAILED"))
    return 0 if ok else 1


def _decrypt(payload: bytes) -> bytes:
    if not payload.startswith(b"BMEM1"):
        raise ValueError("not a BaranMemory backup (bad magic)")
    salt = payload[5:5 + SALT_LEN]
    nonce = payload[5 + SALT_LEN:5 + SALT_LEN + NONCE_LEN]
    blob = payload[5 + SALT_LEN + NONCE_LEN:]
    key = _derive(_load_or_create_key(), salt)
    return AESGCM(key).decrypt(nonce, blob, b"baran-memory-v1")


def cmd_restore() -> int:
    if not BACKUP_FILE.exists():
        raise SystemExit("no backup found: %s" % BACKUP_FILE)
    plaintext = _decrypt(BACKUP_FILE.read_bytes())
    if ENV_FILE.exists():
        stamp = time.strftime("%Y%m%d-%H%M%S")
        safety = ENV_FILE.with_name(".env.pre-restore-%s" % stamp)
        safety.write_bytes(ENV_FILE.read_bytes())
        print("safety copy of current .env: %s" % safety.name)
    ENV_FILE.write_bytes(plaintext)
    print("restored : %s (%d bytes)" % (ENV_FILE, len(plaintext)))
    return 0


def cmd_verify() -> int:
    if not BACKUP_FILE.exists():
        raise SystemExit("no backup found: %s" % BACKUP_FILE)
    plaintext = _decrypt(BACKUP_FILE.read_bytes())
    print("verify   : DECRYPT OK (%d bytes, %d lines)" % (len(plaintext), plaintext.count(b"\n") + 1))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="backup_memory",
                                description="Encrypted backup of the local secret memory.")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("backup", help="encrypt .env into local-backups/.env.enc")
    sub.add_parser("restore", help="decrypt the backup back into .env")
    sub.add_parser("verify", help="decrypt-check the backup without writing")
    args = p.parse_args(argv)
    if args.cmd == "backup":
        return cmd_backup()
    if args.cmd == "restore":
        return cmd_restore()
    if args.cmd == "verify":
        return cmd_verify()
    p.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
