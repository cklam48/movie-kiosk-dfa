"""
kiosk.py
Controller for the Movie Ticketing Kiosk.
Owner: Person A

Connects the DFA to the simulation modules. Each step calls a module
(movies, payment, cli), checks the result, and feeds the matching
input symbol to the DFA.

Flow of one transaction:
    Idle --movie_selected--> Movie_Selected
         --seats_chosen--> Seats_Chosen
         --payment_made--> Payment_Processed      (or --payment_failed / seats_unavailable--> Error_Detected)
         --ticket_dispensed--> Ticket_Dispensed
         --transaction_complete--> Idle
"""

from dfa import KioskDFA, InputSymbol, State
from errors import KioskError, SeatUnavailableError, PaymentFailedError
from payment import PaymentMethod, Ticket


class Kiosk:
    """Runs kiosk transactions by driving the DFA with results from each module."""

    def __init__(self, movies, cli, processor):
        """
        movies:    list of Movie objects (from movies.load_movies)
        cli:       a KioskCLI
        processor: a PaymentProcessor
        Also creates the KioskDFA and the per-transaction data
        (selected movie, seats, change owed).
        """
        pass

    def send(self, symbol):
        """
        Feed one input symbol to the DFA and show the new state.
        Every DFA transition in the program goes through this one method.
        """
        pass

    def run(self):
        """Main loop: show the welcome screen and run transactions until the user quits."""
        pass

    def run_transaction(self):
        """
        Run one full transaction from Idle back to Idle:
            1. select_movie()
            2. choose_seats()
            3. make_payment()     (loops through handle_error() until it succeeds)
            4. dispense_ticket()
        """
        pass

    def select_movie(self):
        """Ask the user for a movie, then send movie_selected."""
        pass

    def choose_seats(self):
        """
        Ask for seats and try to reserve them.
        Success -> send seats_chosen.
        SeatUnavailableError -> send seats_unavailable, then handle_error().
        """
        pass

    def make_payment(self):
        """
        Ask for a payment method (and cash amount) and process it.
        Success -> send payment_made.
        PaymentFailedError -> send payment_failed, then handle_error().
        """
        pass

    def handle_error(self, error):
        """
        Show recovery options and send error_resolved (back to Seats_Chosen).
        If the user picks "repick_seats", release the old seats and ask again.
        If the user picks "retry_payment", go straight back to payment.
        """
        pass

    def dispense_ticket(self):
        """Build the Ticket, show it, send ticket_dispensed, then send transaction_complete."""
        pass
    