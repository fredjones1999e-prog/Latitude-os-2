import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps"))
from latitude_core import (
    ensure_backup_destination_is_external,
    parse_authorized_private_network,
    validate_network_host,
)


class NetworkPolicyTests(unittest.TestCase):
    def test_accepts_small_private_subnet(self):
        self.assertEqual(str(parse_authorized_private_network("192.168.1.42/24")), "192.168.1.0/24")

    def test_accepts_single_private_host(self):
        self.assertEqual(parse_authorized_private_network("10.0.0.5").num_addresses, 1)

    def test_rejects_public_network(self):
        with self.assertRaises(ValueError):
            parse_authorized_private_network("8.8.8.0/24")

    def test_rejects_oversized_private_network(self):
        with self.assertRaises(ValueError):
            parse_authorized_private_network("10.0.0.0/16")

    def test_rejects_ipv6(self):
        with self.assertRaises(ValueError):
            parse_authorized_private_network("fd00::/64")

    def test_accepts_hostname(self):
        self.assertEqual(validate_network_host("example.com"), "example.com")

    def test_rejects_command_input(self):
        with self.assertRaises(ValueError):
            validate_network_host("example.com; rm -rf /")


class BackupPolicyTests(unittest.TestCase):
    def test_destination_outside_source_is_allowed(self):
        target = ensure_backup_destination_is_external("/mnt/usb/backup", ["~/Documents"])
        self.assertEqual(str(target), "/mnt/usb/backup")

    def test_destination_inside_source_is_rejected(self):
        with self.assertRaises(ValueError):
            ensure_backup_destination_is_external("~/Documents/backups", ["~/Documents"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
