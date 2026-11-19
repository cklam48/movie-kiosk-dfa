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
        pass


class PaymentProcessor:
    """Handles cash, card, and e-wallet payments, including simulated failures."""

    def __init__(self, failure_rate=0.2):
        """failure_rate = chance (0.0 to 1.0) that a card or e-wallet payment is declined."""
        pass

    def process(self, method, amount_due, amount_given=None):
        """
        Process a payment and return the change owed in cents.
        amount_given is only used for CASH.
        Raises PaymentFailedError if the payment fails.
        """
        pass

    def _process_cash(self, amount_due, amount_given):
        """Return change in cents. Raises PaymentFailedError if amount_given < amount_due."""
        pass

    def _process_card(self, amount_due):
        """Return 0 (no change). Randomly raises PaymentFailedError based on failure_rate."""
        pass

    def _process_ewallet(self, amount_due):
        """Return 0 (no change). Randomly raises PaymentFailedError based on failure_rate."""
        pass

    def calculate_change(self, amount_due, amount_paid):
        """
        Break change into bills and coins.
        Example: 375 cents -> {"$1": 3, "25¢": 3}
        """
        pass
    