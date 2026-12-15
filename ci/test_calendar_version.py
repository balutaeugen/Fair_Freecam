import unittest
from calendar_version import next_version, parse_version, validate_new


class CalendarVersionTest(unittest.TestCase):
    def test_month_rollover(self):
        self.assertEqual(next_version(27, 1, ["v26.12.9"]), "27.1.0")

    def test_numeric_order_and_reservations(self):
        self.assertEqual(next_version(26, 12, ["v26.12.9", "26.12.10", "26.12.11-alpha.1"]), "26.12.12")

    def test_first_release_and_upstream_tags(self):
        self.assertEqual(next_version(26, 12, ["v1.6.1", "v26.7.1"]), "26.12.0")
        self.assertIsNone(parse_version("v1.6.1"))

    def test_duplicate_and_outdated_releases_fail(self):
        for version in ["26.12.0", "26.12.1", "26.11.99"]:
            with self.subTest(version=version), self.assertRaises(ValueError):
                validate_new(version, ["v26.12.1"])

    def test_newer_release_allowed(self):
        self.assertEqual(validate_new("26.12.10", ["v26.12.9"]), (26, 12, 10))

    def test_future_reservation_fails(self):
        with self.assertRaises(ValueError):
            next_version(26, 12, ["27.1.0"])

    def test_reject_noncanonical_version(self):
        for version in ["26.0.0", "26.13.0", "26.12.01", "26.12.0-alpha.1", "v26.12.0"]:
            with self.subTest(version=version), self.assertRaises(ValueError):
                validate_new(version, [])


if __name__ == "__main__":
    unittest.main()
