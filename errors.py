"""
errors.py
Custom exceptions for the Movie Ticketing Kiosk.
All kiosk errors inherit from KioskError, so they can be caught
together (except KioskError) or individually.
"""


class KioskError(Exception):
    """Base class for all kiosk errors."""
    pass


class InvalidTransitionError(KioskError):
    """Raised when the DFA receives an input not allowed in its current state."""
    pass


class SeatUnavailableError(KioskError):
    """Raised when a selected seat is already taken or does not exist."""
    pass


class PaymentFailedError(KioskError):
    """Raised when a payment is declined or the amount is insufficient."""
    pass


class InvalidInputError(KioskError):
    """Raised when the user enters invalid input at the CLI."""
    pass
