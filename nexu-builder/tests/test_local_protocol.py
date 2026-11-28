"""Tests for core.local_protocol (login crypto + NHL service wiring)."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "nexus-os"))

from core import event_store
from core.local_protocol import (
    open_login_payload,
    resolve_login_key,
    run_nhl_conversation,
    seal_login_payload,
)
from core.login_crypto import LoginCrypto


class _StubCrypto(LoginCrypto):
    """Deterministic stub when cryptography package is unavailable in test host."""

    def __init__(self) -> None:
        super().__init__(os.urandom(32))

    @property
    def backend(self) -> str:
        return "ChaCha20-Poly1305-stub"

    def encrypt(self, plaintext: bytes, associated_data: bytes = b"") -> bytes:
        return b"STUB:" + plaintext

    def decrypt(self, ciphertext: bytes, associated_data: bytes = b"") -> bytes:
        if not ciphertext.startswith(b"STUB:"):
            raise ValueError("tampered")
        return ciphertext[5:]


class LocalProtocolTests(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_dir = event_store.DATA_DIR
        self._orig_db = event_store.DATABASE
        self._orig_init = event_store._initialized
        self._tmp = tempfile.TemporaryDirectory()
        event_store.DATA_DIR = Path(self._tmp.name)
        event_store.DATABASE = event_store.DATA_DIR / "events.sqlite3"
        event_store._initialized = False

    def tearDown(self) -> None:
        event_store.DATA_DIR = self._orig_dir
        event_store.DATABASE = self._orig_db
        event_store._initialized = self._orig_init
        self._tmp.cleanup()

    def test_resolve_login_key_validates_hex_and_length(self) -> None:
        self.assertEqual(len(resolve_login_key("")), 32)
        valid_hex = "ab" * 32
        self.assertEqual(resolve_login_key(valid_hex), bytes.fromhex(valid_hex))
        with self.assertRaises(ValueError):
            resolve_login_key("not-hex")
        with self.assertRaises(ValueError):
            resolve_login_key("abcd")

    def test_login_seal_and_open_records_events_without_secret(self) -> None:
        crypto = _StubCrypto()
        sealed = seal_login_payload("nexus-user:secret-token", crypto)
        opened = open_login_payload(sealed["cipher"], crypto)
        self.assertEqual(opened["plaintext"], "nexus-user:secret-token")

        events = event_store.events_after(0)
        self.assertEqual([e["event_type"] for e in events], ["auth.login.sealed", "auth.login.opened"])
        for ev in events:
            self.assertNotIn("secret-token", str(ev["payload"]))

    def test_open_login_rejects_invalid_base64(self) -> None:
        with self.assertRaises(ValueError):
            open_login_payload("%%%not-base64%%%", _StubCrypto())

    def test_nhl_conversation_records_event_and_decodes_streams(self) -> None:
        result = run_nhl_conversation("node-a", "node-b", ["AB", "CD"])
        self.assertEqual(result["streams"], [["A", "B"], ["C", "D"]])
        self.assertEqual(result["decoded"], ["AB", "CD"])
        events = event_store.events_after(0)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["event_type"], "nhl.converse")
        self.assertEqual(events[0]["payload"]["arguments"], "2")

    def test_nhl_conversation_rejects_empty_or_non_harmonic_arguments(self) -> None:
        with self.assertRaises(ValueError):
            run_nhl_conversation("node-a", "node-b", [])
        with self.assertRaises(ValueError):
            run_nhl_conversation("node-a", "node-b", ["FFFFFF"])


if __name__ == "__main__":
    unittest.main()
