"""Use synthetic identifiers only."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/goodnature"))
from protocol import COMPANY, SERVICE, parse


def packet(data, service=SERVICE, company=COMPANY):
    return SimpleNamespace(service_uuids=[service], manufacturer_data={company: data})


class ProtocolTests(unittest.TestCase):
    def test_strip_identifier(self):
        data = bytes.fromhex("11223344 00340f0004")
        self.assertEqual(parse(packet(data)).payload, data[4:])

    def test_unknown_formats(self):
        data = bytes(9)
        for info in (packet(data, "other"), packet(data, company=12),
                     packet(data[:-1]), packet(data + b"x")):
            self.assertIsNone(parse(info))

    def test_unplug_sequence(self):
        for suffix in ("00340f0004", "00040f0004", "000c0f0003"):
            frame = parse(packet(bytes(4) + bytes.fromhex(suffix)))
            self.assertEqual(frame.payload.hex(), suffix)

    def test_charger_cycle(self):
        for suffix, expected in [
            ("00340f0004", True), ("00040f0004", False),
            ("000c0f0003", False), ("000c100003", False),
            ("003c100003", True), ("0034100004", True),
            ("0014100004", None), ("0024100004", None),
        ]:
            with self.subTest(suffix=suffix):
                frame = parse(packet(bytes(4) + bytes.fromhex(suffix)))
                self.assertIs(frame.charger_connected, expected)
