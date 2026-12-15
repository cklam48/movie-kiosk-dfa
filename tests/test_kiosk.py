"""
tests/test_kiosk.py
Unit and integration tests for the Movie Ticketing Kiosk.
Owner: Everyone (each person writes the tests for their own module)

Run everything (these tests + cases.txt):   py tests/run_tests.py
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# The code lives in src/, so add it to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cli import KioskCLI
from dfa import KioskDFA, State, InputSymbol
from errors import (InvalidInputError, InvalidTransitionError,
                    PaymentFailedError, SeatUnavailableError)
from movies import Movie, SeatMap, load_movies
from payment import PaymentMethod, PaymentProcessor
from kiosk import Kiosk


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
    """Tests for payment.py."""

    def test_cash_exact(self):
        """Exact cash returns 0 change."""
        processor = PaymentProcessor(failure_rate=1.0)
        self.assertEqual(processor.process(PaymentMethod.CASH, 1250, 1250), 0)
        self.assertEqual(processor.calculate_change(1250, 1250), {})

    def test_cash_with_change(self):
        """Overpaying with cash returns the correct change."""
        processor = PaymentProcessor()
        self.assertEqual(processor.process(PaymentMethod.CASH, 1250, 2000), 750)
        self.assertEqual(processor.calculate_change(1250, 2000),
                         {"$5": 1, "$1": 2, "25¢": 2})
        self.assertEqual(processor.calculate_change(1250, 1625),
                         {"$1": 3, "25¢": 3})

    def test_cash_insufficient_raises(self):
        """Underpaying with cash raises PaymentFailedError."""
        processor = PaymentProcessor()
        with self.assertRaises(PaymentFailedError):
            processor.process(PaymentMethod.CASH, 1250, 1000)
        with self.assertRaises(PaymentFailedError):
            processor.process(PaymentMethod.CASH, 1250)
        with self.assertRaises(PaymentFailedError):
            processor.calculate_change(1250, 1000)

    def test_card_always_fails_at_rate_1(self):
        """With failure_rate=1.0, card payment always raises PaymentFailedError."""
        processor = PaymentProcessor(failure_rate=1.0)
        with patch("payment.random.random", return_value=0.999):
            with self.assertRaises(PaymentFailedError):
                processor.process(PaymentMethod.CARD, 1250)


# ---------------------------------------------------------------------------
# Person A: Kiosk integration tests (fake CLI + fake payment processor)
# ---------------------------------------------------------------------------
class FakeCLI:
    """Stands in for KioskCLI: returns scripted answers and records DFA states."""

    def __init__(self, seat_answers, method_answers, recovery_answers=()):
        self.seat_answers = list(seat_answers)          # e.g. [["A1", "A2"]]
        self.method_answers = list(method_answers)      # e.g. [PaymentMethod.CARD]
        self.recovery_answers = list(recovery_answers)  # e.g. ["retry_payment"]
        self.states = []
        self.tickets = []

    def show_welcome(self): pass
    def show_message(self, text): pass
    def show_state(self, state): self.states.append(state)
    def prompt_choice(self, prompt, options): return 0
    def prompt_movie(self, movies): return movies[0]
    def prompt_seats(self, seat_map): return self.seat_answers.pop(0)
    def prompt_payment_method(self): return self.method_answers.pop(0)
    def prompt_amount(self, amount_due): return amount_due
    def prompt_recovery(self, error): return self.recovery_answers.pop(0)
    def show_ticket(self, ticket, change_breakdown=None): self.tickets.append(ticket)


class FakeProcessor:
    """Stands in for PaymentProcessor: fails the first `fail_times` payments, then succeeds."""

    def __init__(self, fail_times=0):
        self.fail_times = fail_times

    def process(self, method, amount_due, amount_given=None):
        if self.fail_times > 0:
            self.fail_times -= 1
            raise PaymentFailedError("Card declined")
        return 0


class TestKiosk(unittest.TestCase):
    """Tests for kiosk.py: full transactions driven through the real DFA."""

    def make_kiosk(self, cli, processor):
        movies = [Movie("Test Movie", "7:00 PM", 1000)]
        return Kiosk(movies, cli, processor)

    def test_happy_path(self):
        """Card purchase of 2 seats ends in Idle with one ticket for $20.00."""
        cli = FakeCLI([["A1", "A2"]], [PaymentMethod.CARD])
        kiosk = self.make_kiosk(cli, FakeProcessor())
        kiosk.run_transaction()
        self.assertEqual(kiosk.dfa.current_state, State.IDLE)
        self.assertEqual(cli.states, [State.MOVIE_SELECTED, State.SEATS_CHOSEN,
                                      State.PAYMENT_PROCESSED, State.TICKET_DISPENSED,
                                      State.IDLE])
        self.assertEqual(cli.tickets[0].total_cents, 2000)

    def test_payment_failed_then_retry(self):
        """A declined card goes to Error_Detected, then a retry succeeds."""
        cli = FakeCLI([["A1"]], [PaymentMethod.CARD, PaymentMethod.CARD], ["retry_payment"])
        kiosk = self.make_kiosk(cli, FakeProcessor(fail_times=1))
        kiosk.run_transaction()
        self.assertIn(State.ERROR_DETECTED, cli.states)
        self.assertEqual(kiosk.dfa.current_state, State.IDLE)
        self.assertEqual(len(cli.tickets), 1)

    def test_seat_taken_then_repick(self):
        """A taken seat goes to Error_Detected; new seats are booked, the taken one is not double-booked."""
        cli = FakeCLI([["A1"], ["B1"]], [PaymentMethod.CARD], ["repick_seats"])
        kiosk = self.make_kiosk(cli, FakeProcessor())
        kiosk.movies[0].seat_map.reserve([(0, 0)])     # someone already has A1
        kiosk.run_transaction()
        self.assertIn(State.ERROR_DETECTED, cli.states)
        self.assertEqual(cli.tickets[0].seats, ["B1"])
        self.assertEqual(kiosk.dfa.current_state, State.IDLE)

    def test_payment_failed_then_repick_releases_old_seats(self):
        """Choosing new seats after a failed payment frees the old ones."""
        cli = FakeCLI([["A1"], ["C3"]], [PaymentMethod.CARD, PaymentMethod.CARD], ["repick_seats"])
        kiosk = self.make_kiosk(cli, FakeProcessor(fail_times=1))
        kiosk.run_transaction()
        seat_map = kiosk.movies[0].seat_map
        self.assertTrue(seat_map.is_available((0, 0)))    # A1 released
        self.assertFalse(seat_map.is_available((2, 2)))   # C3 booked
        self.assertEqual(cli.tickets[0].seats, ["C3"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
