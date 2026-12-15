"""
kiosk.py
Controller for the Movie Ticketing Kiosk.
Owner: Person A

Connects the DFA to the simulation modules. Each step calls a module
(movies, payment, cli), checks the result, and feeds the matching
input symbol to the DFA. Every DFA transition goes through send().

Flow of one transaction:
    Idle --movie_selected--> Movie_Selected
         --seats_chosen--> Seats_Chosen
         --payment_made--> Payment_Processed
                (or --seats_unavailable / payment_failed--> Error_Detected
                    --error_resolved--> Seats_Chosen)
         --ticket_dispensed--> Ticket_Dispensed
         --transaction_complete--> Idle
"""

from dfa import KioskDFA, InputSymbol
from errors import SeatUnavailableError, PaymentFailedError
from payment import PaymentMethod, Ticket


class Kiosk:
    """Runs kiosk transactions by driving the DFA with results from each module."""

    def __init__(self, movies, cli, processor):
        """
        movies:    list of Movie objects (from movies.load_movies)
        cli:       a KioskCLI
        processor: a PaymentProcessor
        """
        self.movies = movies
        self.cli = cli
        self.processor = processor
        self.dfa = KioskDFA()
        self._clear_transaction()

    def _clear_transaction(self):
        """Forget everything about the current transaction."""
        self.movie = None          # the Movie being purchased
        self.seats = []            # reserved seats as (row, col) tuples
        self.seat_labels = []      # the same seats as text, e.g. ["A1", "A2"]
        self.method = None         # PaymentMethod used
        self.change_cents = 0      # change owed to the customer

    def total_cents(self):
        """Ticket price times the number of seats."""
        return self.movie.price_cents * len(self.seats)

    # ------------------------------------------------------------------
    # The single doorway into the DFA
    # ------------------------------------------------------------------
    def send(self, symbol):
        """
        Feed one input symbol to the DFA and show the new state.
        Every DFA transition in the program goes through this one method.
        """
        new_state = self.dfa.transition(symbol)
        self.cli.show_state(new_state)
        return new_state

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self):
        """Main loop: show the welcome screen and run transactions until the user quits."""
        try:
            while True:
                self.cli.show_welcome()
                choice = self.cli.prompt_choice("What would you like to do?",
                                                ["Buy tickets", "Quit"])
                if choice == 1:
                    self.cli.show_message("Thanks for visiting. Goodbye!")
                    break
                self.run_transaction()
        except (KeyboardInterrupt, EOFError):
            # Ctrl+C or end of input: shut down cleanly instead of crashing
            self.cli.show_message("\nKiosk shut down.")

    def run_transaction(self):
        """
        Run one full transaction from Idle back to Idle:
            1. select_movie()
            2. choose_seats()     (repeats until seats are reserved)
            3. make_payment()     (repeats until a payment succeeds)
            4. dispense_ticket()
        """
        self._clear_transaction()
        self.select_movie()
        self.choose_seats()
        while not self.make_payment():
            pass
        self.dispense_ticket()

    # ------------------------------------------------------------------
    # Steps of a transaction
    # ------------------------------------------------------------------
    def select_movie(self):
        """Ask the user for a movie, then send movie_selected."""
        self.movie = self.cli.prompt_movie(self.movies)
        self.send(InputSymbol.MOVIE_SELECTED)

    def choose_seats(self):
        """
        Ask for seats, send seats_chosen, then check availability.
        Taken seats -> send seats_unavailable, recover, and ask again.
        Returns once the seats are reserved (DFA is in Seats_Chosen).
        """
        seat_map = self.movie.seat_map
        while True:
            labels = self.cli.prompt_seats(seat_map)
            seats = [seat_map.parse_seat(label) for label in labels]

            # The user has chosen seats. The first time this moves
            # Movie_Selected -> Seats_Chosen; after an error it is a self-loop.
            self.send(InputSymbol.SEATS_CHOSEN)

            # Now the kiosk checks whether those seats are actually free
            try:
                seat_map.reserve(seats)
            except SeatUnavailableError as error:
                self.send(InputSymbol.SEATS_UNAVAILABLE)
                self.handle_error(error)   # back to Seats_Chosen; pick again
                continue

            self.seats = seats
            self.seat_labels = labels
            return

    def make_payment(self):
        """
        Ask for a payment method (and cash amount) and process it.
        Returns True if the payment succeeded, False if it failed
        (after the user has chosen how to recover).
        """
        total = self.total_cents()
        self.method = self.cli.prompt_payment_method()

        amount_given = None
        if self.method == PaymentMethod.CASH:
            amount_given = self.cli.prompt_amount(total)

        try:
            change = self.processor.process(self.method, total, amount_given)
        except PaymentFailedError as error:
            self.send(InputSymbol.PAYMENT_FAILED)
            choice = self.handle_error(error)
            if choice == "repick_seats":
                # Free the old seats, then choose new ones
                self.movie.seat_map.release(self.seats)
                self.seats = []
                self.seat_labels = []
                self.choose_seats()
            return False

        self.change_cents = change or 0
        self.send(InputSymbol.PAYMENT_MADE)
        return True

    def handle_error(self, error):
        """
        Show recovery options, send error_resolved (back to Seats_Chosen),
        and return the user's choice: "retry_payment" or "repick_seats".
        """
        choice = self.cli.prompt_recovery(error)
        self.send(InputSymbol.ERROR_RESOLVED)
        return choice

    def dispense_ticket(self):
        """Build and show the Ticket and the change in bills/coins, then finish the transaction."""
        ticket = Ticket(
            movie=self.movie,
            seats=self.seat_labels,
            total_cents=self.total_cents(),
            method=self.method,
            change_cents=self.change_cents,
        )

        # Break the change into bills and coins (only cash payments have change)
        change_breakdown = {}
        if self.change_cents > 0:
            amount_paid = ticket.total_cents + self.change_cents
            change_breakdown = self.processor.calculate_change(ticket.total_cents, amount_paid)

        self.cli.show_ticket(ticket, change_breakdown)
        self.send(InputSymbol.TICKET_DISPENSED)
        self.send(InputSymbol.TRANSACTION_COMPLETE)
        