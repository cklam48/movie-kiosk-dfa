"""
main.py
Entry point for the Movie Ticketing Kiosk.
Run with:  py main.py
"""

from cli import KioskCLI
from kiosk import Kiosk
from movies import load_movies
from payment import PaymentProcessor


def main():
    """Build every module, hand them to the Kiosk, and start it."""
    movies = load_movies()
    cli = KioskCLI()
    processor = PaymentProcessor()
    kiosk = Kiosk(movies, cli, processor)
    kiosk.run()


if __name__ == "__main__":
    main()
    