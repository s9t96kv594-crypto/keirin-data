import unittest

from scripts.formation import expand_formation, summarize_formation


class FormationTests(unittest.TestCase):
    def test_example_excludes_duplicate_car_numbers(self):
        self.assertEqual(
            expand_formation("23-23-456"),
            ["2-3-4", "2-3-5", "2-3-6", "3-2-4", "3-2-5", "3-2-6"],
        )

    def test_single_ticket(self):
        self.assertEqual(expand_formation("1-2-3"), ["1-2-3"])

    def test_overlapping_positions(self):
        tickets = expand_formation("12-123-34")
        self.assertEqual(len(tickets), len(set(tickets)))
        self.assertTrue(all(len(set(t.split("-"))) == 3 for t in tickets))

    def test_invalid_formation(self):
        for spec in ("12-34", "1--23", "11-2-3", "0-2-3", "1-2-8"):
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    expand_formation(spec)

    def test_stake_summary(self):
        result = summarize_formation("23-23-456", 100)
        self.assertEqual(result["ticket_count"], 6)
        self.assertEqual(result["total_stake_yen"], 600)


if __name__ == "__main__":
    unittest.main()
