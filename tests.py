"""
tests.py
Test scenarios for the Movie Ticketing Kiosk.
Owner: Everyone (each person writes the tests for their own module)

Run all tests:   py -m unittest tests -v
"""

import unittest
from unittest.mock import patch

from cli import KioskCLI
from dfa import KioskDFA, State, InputSymbol
from errors import (InvalidInputError, InvalidTransitionError,
                    PaymentFailedError, SeatUnavailableError)
from movies import Movie, SeatMap, load_movies
from payment import PaymentMethod


# ---------------------------------------------------------------------------
# DFA tests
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
# Movies, seats, and CLI tests
# ---------------------------------------------------------------------------
class TestSeats(unittest.TestCase):
    """Tests for movies.py"""

    def setUp(self):
        """Run before every test: a fresh 5x8 seat map"""
        self.seats = SeatMap(5, 8)

    def test_reserve_open_seats(self):
        """Reserving open seats succeeds and marks them taken"""
        a1, a2 = self.seats.parse_seat("A1"), self.seats.parse_seat("A2")
        self.seats.reserve([a1, a2])
        self.assertFalse(self.seats.is_available(a1))
        self.assertFalse(self.seats.is_available(a2))
        self.assertTrue(self.seats.is_available(self.seats.parse_seat("A3")))

    def test_reserve_taken_seat_raises(self):
        """Reserving a taken seat raises SeatUnavailableError and books nothing"""
        self.seats.reserve([(0, 1)])                     # A2 is now taken
        with self.assertRaises(SeatUnavailableError):
            self.seats.reserve([(0, 0), (0, 1)])         # A1 is open, A2 is taken
        self.assertTrue(self.seats.is_available((0, 0)))  # all or nothing: A1 not booked

    def test_invalid_seat_text_raises(self):
        """parse_seat("Z99") raises InvalidInputError"""
        for bad in ["Z99", "A9", "F1", "A0", "1A", "", "A", "AB", "A-1"]:
            with self.assertRaises(InvalidInputError, msg=bad):
                self.seats.parse_seat(bad)

    def test_parse_seat(self):
        """'B4' -> (1, 3), lowercase and spaces are fine, and label() goes back the other way"""
        self.assertEqual(self.seats.parse_seat("B4"), (1, 3))
        self.assertEqual(self.seats.parse_seat(" e8 "), (4, 7))
        self.assertEqual(self.seats.label((1, 3)), "B4")

    def test_release(self):
        """Released seats can be reserved again"""
        self.seats.reserve([(2, 2)])
        self.seats.release([(2, 2)])
        self.assertTrue(self.seats.is_available((2, 2)))
        self.seats.reserve([(2, 2)])  # should not raise

    def test_display_shows_taken_seats(self):
        """display() has one line per row, with [X] for taken seats"""
        self.seats.reserve([(0, 0)])
        text = self.seats.display()
        self.assertIn(" A  [X][ ]", text)
        self.assertIn(" E  [ ]", text)

    def test_movie_str(self):
        """Movie prints as 'Title - Time - $Price', with cents formatted correctly"""
        self.assertEqual(str(Movie("Dune: Part Three", "7:30 PM", 1250)),
                         "Dune: Part Three - 7:30 PM - $12.50")
        self.assertEqual(str(Movie("Cheap", "1:00 PM", 905)), "Cheap - 1:00 PM - $9.05")

    def test_load_movies(self):
        """load_movies() returns Movie objects that each have their own seat map"""
        movies = load_movies()
        self.assertGreater(len(movies), 0)
        self.assertTrue(all(isinstance(m, Movie) for m in movies))
        movies[0].seat_map.reserve([(0, 0)])
        self.assertTrue(movies[1].seat_map.is_available((0, 0)))


class TestCLI(unittest.TestCase):
    """Tests for cli.py, with input() faked by a list of answers and print() silenced"""

    def run_with_input(self, answers, func, *args):
        with patch("builtins.input", side_effect=answers), patch("builtins.print"):
            return func(*args)

    def test_prompt_choice_loops_until_valid(self):
        """Bad answers are rejected, and '2' returns index 1"""
        result = self.run_with_input(["0", "abc", "3", "2"], KioskCLI().prompt_choice,
                                     "Pay with?", ["Cash", "Card"])
        self.assertEqual(result, 1)

    def test_prompt_amount_returns_cents(self):
        """'15.50' -> 1550 cents, and invalid amounts are asked again"""
        result = self.run_with_input(["abc", "-5", "1.234", "15.50"], KioskCLI().prompt_amount, 1250)
        self.assertEqual(result, 1550)
        self.assertEqual(self.run_with_input(["$20"], KioskCLI().prompt_amount, 1250), 2000)

    def test_prompt_seats(self):
        """Invalid or repeated seats are asked again, and valid seats come back uppercase"""
        seat_map = SeatMap(5, 8)
        result = self.run_with_input(["", "Z9", "A1, A1", "a1, b2"], KioskCLI().prompt_seats, seat_map)
        self.assertEqual(result, ["A1", "B2"])

    def test_prompt_recovery(self):
        """Payment errors offer both options, and seat errors only offer repicking seats"""
        cli = KioskCLI()
        self.assertEqual(self.run_with_input(["1"], cli.prompt_recovery, PaymentFailedError("declined")),
                         "retry_payment")
        self.assertEqual(self.run_with_input(["2"], cli.prompt_recovery, PaymentFailedError("declined")),
                         "repick_seats")
        self.assertEqual(self.run_with_input(["1"], cli.prompt_recovery, SeatUnavailableError("taken")),
                         "repick_seats")

    def test_prompt_payment_method(self):
        """Option 3 is E-Wallet"""
        self.assertEqual(self.run_with_input(["3"], KioskCLI().prompt_payment_method),
                         PaymentMethod.EWALLET)


# ---------------------------------------------------------------------------
# Payment tests
# ---------------------------------------------------------------------------
class TestPayment(unittest.TestCase):
    """Tests for payment.py. Replace each skipTest with a real test."""

    def test_cash_exact(self):
        """Exact cash returns 0 change."""
        self.skipTest("TODO")

    def test_cash_with_change(self):
        """Overpaying with cash returns the correct change."""
        self.skipTest("TODO")

    def test_cash_insufficient_raises(self):
        """Underpaying with cash raises PaymentFailedError."""
        self.skipTest("TODO")

    def test_card_always_fails_at_rate_1(self):
        """With failure_rate=1.0, card payment always raises PaymentFailedError."""
        self.skipTest("TODO")


if __name__ == "__main__":
    unittest.main(verbosity=2)
    