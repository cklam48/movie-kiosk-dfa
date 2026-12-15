"""
payment.py
Payment processing, change calculation, and tickets for the Movie Ticketing Kiosk.
Owner: Person C

Produces DFA inputs:
    payment_made   -> PaymentProcessor.process() succeeds
    payment_failed -> PaymentProcessor.process() raises PaymentFailedError

All money is stored as integer cents (e.g. $12.50 = 1250).
"""

import random
from dataclasses import dataclass
from enum import Enum

from errors import PaymentFailedError
from movies import format_money


class PaymentMethod(Enum):
    """The payment methods the kiosk accepts."""
    CASH = "Cash"
    CARD = "Card"
    EWALLET = "E-Wallet"


@dataclass
class Ticket:
    """The ticket dispensed at the end of a successful transaction."""
    movie: object          # the Movie that was purchased
    seats: list            # list of seat labels, e.g. ["A1", "A2"]
    total_cents: int
    method: PaymentMethod
    change_cents: int = 0

    def __str__(self):
        """Return the ticket formatted for printing."""
        return "\n".join([
            "MOVIE TICKET",
            f"Movie: {self.movie.title}",
            f"Showtime: {self.movie.showtime}",
            f"Seats: {', '.join(self.seats)}",
            f"Total: {format_money(self.total_cents)}",
            f"Payment: {self.method.value}",
            f"Change: {format_money(self.change_cents)}",
        ])


class PaymentProcessor:
    """Handles cash, card, and e-wallet payments, including simulated failures."""

    def __init__(self, failure_rate=0.2):
        """failure_rate = chance (0.0 to 1.0) that a card or e-wallet payment is declined."""
        if not 0 <= failure_rate <= 1:
            raise ValueError("failure_rate must be between 0 and 1")
        self.failure_rate = failure_rate

    def process(self, method, amount_due, amount_given=None):
        """
        Process a payment and return the change owed in cents.
        amount_given is only used for CASH.
        Raises PaymentFailedError if the payment fails.
        """
        if amount_due < 0:
            raise PaymentFailedError("Amount due cannot be negative")
        if method == PaymentMethod.CASH:
            return self._process_cash(amount_due, amount_given)
        if method == PaymentMethod.CARD:
            return self._process_card(amount_due)
        if method == PaymentMethod.EWALLET:
            return self._process_ewallet(amount_due)
        raise PaymentFailedError("Unsupported payment method")

    def _process_cash(self, amount_due, amount_given):
        """Return change in cents. Raises PaymentFailedError if amount_given < amount_due."""
        if amount_given is None:
            raise PaymentFailedError("Please insert cash")
        if amount_given < amount_due:
            raise PaymentFailedError(
                f"Insufficient cash: {format_money(amount_due - amount_given)} more needed"
            )
        return amount_given - amount_due

    def _process_card(self, amount_due):
        """Return 0 (no change). Randomly raises PaymentFailedError based on failure_rate."""
        if random.random() < self.failure_rate:
            raise PaymentFailedError("Card payment declined. Please try again")
        return 0

    def _process_ewallet(self, amount_due):
        """Return 0 (no change). Randomly raises PaymentFailedError based on failure_rate."""
        if random.random() < self.failure_rate:
            raise PaymentFailedError("E-wallet payment declined. Please try again")
        return 0

    def calculate_change(self, amount_due, amount_paid):
        """
        Break change into bills and coins.
        Example: 375 cents -> {"$1": 3, "25¢": 3}
        Exact payment returns {}. Underpayment raises PaymentFailedError.
        """
        remaining = self._process_cash(amount_due, amount_paid)
        denominations = [
            (10000, "$100"), (5000, "$50"), (2000, "$20"),
            (1000, "$10"), (500, "$5"), (100, "$1"),
            (25, "25¢"), (10, "10¢"), (5, "5¢"), (1, "1¢"),
        ]
        change = {}
        for value, label in denominations:
            count, remaining = divmod(remaining, value)
            if count:
                change[label] = count
        return change
