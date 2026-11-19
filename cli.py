"""
cli.py
Command-line interface for the Movie Ticketing Kiosk.
Owner: Person B

All user input and screen output happens here. Other modules never call
input() or print() directly. Every prompt loops until the input is valid.
"""

from errors import InvalidInputError


class KioskCLI:
    """Handles all printing and user input for the kiosk."""

    def show_welcome(self):
        """Print the welcome screen (shown in the Idle state)."""
        pass

    def show_state(self, state):
        """Print the current DFA state, e.g. '[DFA: Seats_Chosen]'. Useful for demos and the report."""
        pass

    def show_message(self, text):
        """Print a general message or error to the user."""
        pass

    def prompt_choice(self, prompt, options):
        """
        Show a numbered list of options and return the index the user picks.
        Loops until the user enters a valid number.
        Example: options = ["Cash", "Card"] -> user types 2 -> returns 1
        """
        pass

    def prompt_movie(self, movies):
        """Show the movie list and return the Movie the user picks."""
        pass

    def prompt_seats(self, seat_map):
        """
        Show the seat map and ask for seats, e.g. "A1, A2".
        Returns a list of seat strings like ["A1", "A2"].
        (SeatMap.parse_seat handles converting them to grid positions.)
        """
        pass

    def prompt_payment_method(self):
        """Ask for Cash / Card / E-Wallet and return a PaymentMethod."""
        pass

    def prompt_amount(self, amount_due):
        """
        Ask how much cash is inserted (in dollars, e.g. "20" or "15.50")
        and return it as integer cents. Loops until valid.
        """
        pass

    def prompt_recovery(self, error):
        """
        Show the error and recovery options, and return the user's choice:
            "retry_payment"  -> try paying again
            "repick_seats"   -> choose different seats
        """
        pass

    def show_ticket(self, ticket):
        """Print the final ticket and any change owed."""
        pass
    