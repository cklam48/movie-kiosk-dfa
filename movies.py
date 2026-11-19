"""
movies.py
Movies and seat management for the Movie Ticketing Kiosk.
Owner: Person B

Produces DFA inputs:
    seats_chosen      -> SeatMap.reserve() succeeds
    seats_unavailable -> SeatMap.reserve() raises SeatUnavailableError
"""

from errors import SeatUnavailableError, InvalidInputError


class SeatMap:
    """A grid of seats for one movie showing. Rows are letters (A, B, ...), columns are numbers (1, 2, ...)."""

    def __init__(self, rows, cols):
        """Build a rows x cols grid with every seat available."""
        pass

    def display(self):
        """
        Return the seat grid as a string for printing.
        Example: [ ] = open, [X] = taken.
        """
        pass

    def parse_seat(self, text):
        """
        Convert user text like "B4" into a (row, col) tuple, e.g. (1, 3).
        Raises InvalidInputError if the text is not a real seat.
        """
        pass

    def is_available(self, seat):
        """Return True if the (row, col) seat is open."""
        pass

    def reserve(self, seats):
        """
        Book a list of (row, col) seats. All or nothing:
        if ANY seat is taken, book none of them and raise SeatUnavailableError.
        """
        pass

    def release(self, seats):
        """Mark a list of (row, col) seats as open again (used in error recovery)."""
        pass


class Movie:
    """One movie showing: title, showtime, ticket price, and its seat map."""

    def __init__(self, title, showtime, price_cents, rows=5, cols=8):
        """
        price_cents is an int (e.g. $12.50 = 1250).
        Creates a SeatMap with the given rows and cols.
        """
        pass

    def __str__(self):
        """Return a display line for the menu, e.g. 'Dune: Part Three - 7:30 PM - $12.50'."""
        pass


def load_movies():
    """Return a hardcoded list of Movie objects for the kiosk to offer."""
    pass
