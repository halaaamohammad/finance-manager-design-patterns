import contextlib
import io
import unittest

from balance.balance import Balance
from main import main


class TestMain(unittest.TestCase):

    def run_main(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main()
        return output.getvalue()

    def tearDown(self):
        Balance.get_instance().clear_observers()

    def test_main_processes_all_transactions_including_the_adapted_one(self):
        output = self.run_main()
        self.assertIn("Adding transactions...", output)
        self.assertIn("balance: $1,375.00", output)
        self.assertIn("Net balance: $1,375.00", output)

    def test_main_shows_exactly_one_low_balance_alert(self):
        output = self.run_main()
        self.assertEqual(output.count("ALERT"), 1)
        self.assertIn(
            "ALERT: balance $50.00 is below the $100.00 threshold!", output
        )

    def test_main_demonstrates_undo_and_redo(self):
        output = self.run_main()
        self.assertIn("Undoing the last transaction...", output)
        self.assertIn("Net balance: $175.00", output)
        self.assertIn("Redoing it...", output)

    def test_main_can_be_run_twice_with_the_same_result(self):
        self.assertEqual(self.run_main(), self.run_main())


if __name__ == "__main__":
    unittest.main()
