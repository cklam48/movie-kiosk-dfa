"""
cli.py
Command-line interface for the Movie Ticketing Kiosk

All user input and screen output happens here, no other module calls
input() or print() directly, and every prompt loops until the input is valid
"""

from decimal import Decimal, InvalidOperation

from errors import InvalidInputError, SeatUnavailableError
from movies import format_money
from payment import PaymentMethod


class KioskCLI:
    """Handle all printing and user input for the kiosk"""

    def _ask(self, prompt):
        """Read one line from the user, with surrounding spaces removed"""
        return input(prompt).strip()

    def show_welcome(self):
        """Print the welcome screen, shown in the Idle state"""
        print()
        print("=" * 40)
        print("   WELCOME TO THE MOVIE TICKET KIOSK")
        print("=" * 40)

    def show_state(self, state):
        """Print the current DFA state, for example '[DFA: Seats_Chosen]', for demos and the report"""
        # Accept either a State enum (has .value) or a plain string
        name = getattr(state, "value", state)
        print(f"[DFA: {name}]")

    def show_message(self, text):
        """Print a general message or error to the user"""
        print(text)

    def prompt_choice(self, prompt, options):
        """
        Show a numbered list of options and return the index the user picks,
        looping until the user enters a valid number
        Example: options = ["Cash", "Card"] -> user types 2 -> returns 1
        """
        print()
        print(prompt)
        for number, option in enumerate(options, start=1):
            print(f"  {number}. {option}")

        while True:
            answer = self._ask(f"Enter 1-{len(options)}: ")
            if answer.isdigit() and 1 <= int(answer) <= len(options):
                return int(answer) - 1
            print(f"Please enter a number from 1 to {len(options)}.")

    def prompt_movie(self, movies):
        """Show the movie list and return the Movie the user picks"""
        index = self.prompt_choice("Which movie would you like to see?", [str(m) for m in movies])
        return movies[index]

    def prompt_seats(self, seat_map):
        """
        Show the seat map and ask for seats, for example "A1, A2"
        Return a list of seat strings like ["A1", "A2"]
        SeatMap.parse_seat converts those strings into grid positions

        Only check that the seats are real and not repeated
        SeatMap.reserve() checks whether they are already taken, so the
        kiosk can send seats_unavailable to the DFA
        """
        print()
        print(seat_map.display())

        while True:
            answer = self._ask("Enter seats separated by commas (e.g. A1, A2): ")
            seats = [part.strip().upper() for part in answer.split(",") if part.strip()]

            if not seats:
                print("Please enter at least one seat.")
                continue
            if len(set(seats)) != len(seats):
                print("You entered the same seat more than once. Please try again.")
                continue

            try:
                for seat in seats:
                    seat_map.parse_seat(seat)   # raises InvalidInputError if it's not a real seat
            except InvalidInputError as error:
                print(f"Invalid seat: {error}")
                continue

            return seats

    def prompt_payment_method(self):
        """Ask for Cash, Card, or E-Wallet and return a PaymentMethod"""
        methods = list(PaymentMethod)
        index = self.prompt_choice("How would you like to pay?", [m.value for m in methods])
        return methods[index]

    def prompt_amount(self, amount_due):
        """
        Ask how much cash is inserted, in dollars such as "20" or "15.50",
        and return it as integer cents, looping until the input is valid

        Decimal is used instead of float so "15.50" becomes exactly 1550 cents,
        and the amount is not checked against the total, because an underpayment
        is a payment failure that payment.py reports so the DFA can go to Error_Detected
        """
        print(f"Amount due: {format_money(amount_due)}")
        while True:
            answer = self._ask("Insert cash (in dollars): $").lstrip("$")
            try:
                dollars = Decimal(answer)
                if not dollars.is_finite() or dollars <= 0:
                    print("Please enter an amount greater than $0.")
                    continue
                if dollars != dollars.quantize(Decimal("0.01")):
                    print("Please use at most 2 decimal places.")
                    continue
            except InvalidOperation:
                print("Please enter an amount like 20 or 15.50.")
                continue

            return int(dollars * 100)

    def prompt_recovery(self, error):
        """
        Show the error and recovery options, and return the user's choice:
            "retry_payment"  -> try paying again
            "repick_seats"   -> choose different seats

        After a seat error there is no payment to retry, so only
        "repick_seats" is offered
        """
        print()
        print(f"Problem: {error}")

        if isinstance(error, SeatUnavailableError):
            options = [("Choose different seats", "repick_seats")]
        else:
            options = [
                ("Try paying again", "retry_payment"),
                ("Choose different seats", "repick_seats"),
            ]

        index = self.prompt_choice("What would you like to do?", [label for label, _ in options])
        return options[index][1]

    def show_ticket(self, ticket, change_breakdown=None):
        """
        Print the final ticket and the change being dispensed

        change_breakdown is the dict from PaymentProcessor.calculate_change,
        for example {"$5": 1, "25¢": 2}, which prints as "1 x $5, 2 x 25¢"
        """
        print()
        print("=" * 40)
        print(ticket)   # Ticket.__str__ (payment.py) builds the ticket text
        print("=" * 40)
        if ticket.change_cents > 0:
            if change_breakdown:
                coins = ", ".join(f"{count} x {label}" for label, count in change_breakdown.items())
            else:
                coins = format_money(ticket.change_cents)
            print(f"Dispensing change: {coins}")
        print("Enjoy the movie!")
