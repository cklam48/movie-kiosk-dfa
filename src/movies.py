"""
movies.py
Movies and seat management for the Movie Ticketing Kiosk

Produces DFA inputs:
    seats_chosen      -> SeatMap.reserve() succeeds
    seats_unavailable -> SeatMap.reserve() raises SeatUnavailableError
"""

from errors import SeatUnavailableError, InvalidInputError


def format_money(cents):
    """Turn integer cents into a dollar string, for example 1250 -> '$12.50', without using floats"""
    return f"${cents // 100}.{cents % 100:02d}"


class SeatMap:
    """A grid of seats for one movie showing, with letter rows (A, B, ...) and numbered columns (1, 2, ...)"""

    def __init__(self, rows, cols):
        """Build a rows x cols grid with every seat available"""
        if not 1 <= rows <= 26:
            raise ValueError("rows must be between 1 and 26 (one letter per row)")
        if cols < 1:
            raise ValueError("cols must be at least 1")
        self.rows = rows
        self.cols = cols
        # taken[r][c] is True when seat (r, c) is booked
        self.taken = [[False] * cols for _ in range(rows)]

    def display(self):
        """
        Return the seat grid as a string for printing
        Example: [ ] = open, [X] = taken
        """
        # Header row of column numbers, each centered over its 3-character seat box
        header = "    " + "".join(f"{c + 1:^3}" for c in range(self.cols))
        lines = [header]
        for r in range(self.rows):
            boxes = "".join("[X]" if self.taken[r][c] else "[ ]" for c in range(self.cols))
            lines.append(f" {chr(ord('A') + r)}  {boxes}")
        lines.append("    [ ] = open   [X] = taken")
        return "\n".join(lines)

    def parse_seat(self, text):
        """
        Convert user text like "B4" into a (row, col) tuple, for example (1, 3)
        Raise InvalidInputError if the text is not a real seat
        """
        cleaned = text.strip().upper()
        if len(cleaned) < 2:
            raise InvalidInputError(f"'{text.strip()}' is not a seat (try something like A1)")

        letter, number = cleaned[0], cleaned[1:]
        if not ("A" <= letter <= "Z") or not number.isdigit():
            raise InvalidInputError(f"'{text.strip()}' is not a seat (try something like A1)")

        row = ord(letter) - ord("A")
        col = int(number) - 1
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            raise InvalidInputError(f"seat {cleaned} does not exist in this theater")
        return (row, col)

    def label(self, seat):
        """Convert a (row, col) tuple back into text, for example (1, 3) -> 'B4'"""
        row, col = seat
        return f"{chr(ord('A') + row)}{col + 1}"

    def is_available(self, seat):
        """Return True if the (row, col) seat is open"""
        row, col = seat
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return False
        return not self.taken[row][col]

    def reserve(self, seats):
        """
        Book a list of (row, col) seats, all or nothing:
        if any seat is taken, book none of them and raise SeatUnavailableError
        """
        # Check every seat first, so nothing gets booked if one of them fails
        unavailable = [self.label(seat) for seat in seats if not self.is_available(seat)]
        if unavailable:
            raise SeatUnavailableError(f"seat(s) not available: {', '.join(unavailable)}")

        for row, col in seats:
            self.taken[row][col] = True

    def release(self, seats):
        """Mark a list of (row, col) seats as open again, for error recovery"""
        for row, col in seats:
            if 0 <= row < self.rows and 0 <= col < self.cols:
                self.taken[row][col] = False


class Movie:
    """One movie showing: title, showtime, ticket price, and its seat map"""

    def __init__(self, title, showtime, price_cents, rows=5, cols=8):
        """
        price_cents is an int (for example, $12.50 = 1250)
        Create a SeatMap with the given rows and cols
        """
        self.title = title
        self.showtime = showtime
        self.price_cents = price_cents
        self.seat_map = SeatMap(rows, cols)

    def __str__(self):
        """Return a display line for the menu, for example 'Dune: Part Three - 7:30 PM - $12.50'"""
        return f"{self.title} - {self.showtime} - {format_money(self.price_cents)}"


def load_movies():
    """Return a hardcoded list of Movie objects for the kiosk to offer"""
    return [
        Movie("The Automaton", "1:15 PM", 1050),
        Movie("Midnight Transition", "4:00 PM", 1250),
        Movie("Accept State", "7:30 PM", 1400),
        Movie("Error Detected", "10:00 PM", 1100, rows=4, cols=6),
    ]
