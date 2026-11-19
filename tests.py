"""
tests.py
Test scenarios for the Movie Ticketing Kiosk.
Owner: Everyone (each person writes the tests for their own module)

Run all tests:   py -m unittest tests -v
"""

import unittest

from dfa import KioskDFA, State, InputSymbol
from errors import InvalidTransitionError


# ---------------------------------------------------------------------------
# Person A: DFA tests
# ---------------------------------------------------------------------------
class TestDFA(unittest.TestCase):
    """Tests for the DFA core (dfa.py)."""

    def setUp(self):
        """Runs before EVERY test: start each test with a fresh DFA."""
        self.dfa = KioskDFA()

    def test_starts_in_idle(self):
        """q0 should be Idle, and Idle is accepting."""
        self.assertEqual(self.dfa.current_state, State.IDLE)
        self.assertTrue(self.dfa.is_accepting())

    def test_happy_path(self):
        """A full successful transaction ends back in Idle."""
        for symbol in [
            InputSymbol.MOVIE_SELECTED,
            InputSymbol.SEATS_CHOSEN,
            InputSymbol.PAYMENT_MADE,
            InputSymbol.TICKET_DISPENSED,
            InputSymbol.TRANSACTION_COMPLETE,
        ]:
            self.dfa.transition(symbol)
        self.assertEqual(self.dfa.current_state, State.IDLE)
        self.assertTrue(self.dfa.is_accepting())

    def test_payment_failed_then_recovered(self):
        """payment_failed -> Error_Detected, error_resolved -> Seats_Chosen."""
        self.dfa.transition(InputSymbol.MOVIE_SELECTED)
        self.dfa.transition(InputSymbol.SEATS_CHOSEN)
        self.dfa.transition(InputSymbol.PAYMENT_FAILED)
        self.assertEqual(self.dfa.current_state, State.ERROR_DETECTED)
        self.assertFalse(self.dfa.is_accepting())
        self.dfa.transition(InputSymbol.ERROR_RESOLVED)
        self.assertEqual(self.dfa.current_state, State.SEATS_CHOSEN)

    def test_invalid_input_is_ignored(self):
        """An input with no listed transition is a self-loop (state unchanged)."""
        self.dfa.transition(InputSymbol.PAYMENT_MADE)   # not allowed in Idle
        self.assertEqual(self.dfa.current_state, State.IDLE)

    def test_symbol_outside_alphabet_raises(self):
        """Anything not in Σ raises InvalidTransitionError."""
        with self.assertRaises(InvalidTransitionError):
            self.dfa.transition("not_a_symbol")


# ---------------------------------------------------------------------------
# Person B: Movies, seats, and CLI tests
# ---------------------------------------------------------------------------
class TestSeats(unittest.TestCase):
    """Tests for movies.py. Replace each skipTest with a real test."""

    def test_reserve_open_seats(self):
        """Reserving open seats succeeds and marks them taken."""
        self.skipTest("TODO: Person B")

    def test_reserve_taken_seat_raises(self):
        """Reserving a taken seat raises SeatUnavailableError and books nothing."""
        self.skipTest("TODO: Person B")

    def test_invalid_seat_text_raises(self):
        """parse_seat("Z99") raises InvalidInputError."""
        self.skipTest("TODO: Person B")


# ---------------------------------------------------------------------------
# Person C: Payment tests
# ---------------------------------------------------------------------------
class TestPayment(unittest.TestCase):
    """Tests for payment.py. Replace each skipTest with a real test."""

    def test_cash_exact(self):
        """Exact cash returns 0 change."""
        self.skipTest("TODO: Person C")

    def test_cash_with_change(self):
        """Overpaying with cash returns the correct change."""
        self.skipTest("TODO: Person C")

    def test_cash_insufficient_raises(self):
        """Underpaying with cash raises PaymentFailedError."""
        self.skipTest("TODO: Person C")

    def test_card_always_fails_at_rate_1(self):
        """With failure_rate=1.0, card payment always raises PaymentFailedError."""
        self.skipTest("TODO: Person C")


if __name__ == "__main__":
    unittest.main(verbosity=2)
    