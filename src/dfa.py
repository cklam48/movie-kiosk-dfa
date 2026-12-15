"""
dfa.py
DFA core for the Movie Ticketing Kiosk.
Defines the 5-tuple (Q, Σ, δ, q0, F) and the logic to move between states.

Design decision: δ is a total function. Any (state, input) pair not listed
in the transition table loops back to the same state, so invalid actions
are ignored instead of crashing the kiosk or trapping it in a dead state.
"""

from enum import Enum

from errors import InvalidTransitionError


# ---------------------------------------------------------------------------
# Q: the set of states
# ---------------------------------------------------------------------------
class State(Enum):
    """Q: the set of states the kiosk can be in."""
    IDLE = "Idle"
    MOVIE_SELECTED = "Movie_Selected"
    SEATS_CHOSEN = "Seats_Chosen"
    PAYMENT_PROCESSED = "Payment_Processed"
    TICKET_DISPENSED = "Ticket_Dispensed"
    ERROR_DETECTED = "Error_Detected"


# ---------------------------------------------------------------------------
# Σ: the input alphabet
# ---------------------------------------------------------------------------
class InputSymbol(Enum):
    """Σ: the input alphabet the kiosk responds to."""
    MOVIE_SELECTED = "movie_selected"
    SEATS_CHOSEN = "seats_chosen"
    PAYMENT_MADE = "payment_made"
    SEATS_UNAVAILABLE = "seats_unavailable"
    PAYMENT_FAILED = "payment_failed"
    ERROR_RESOLVED = "error_resolved"
    TICKET_DISPENSED = "ticket_dispensed"
    TRANSACTION_COMPLETE = "transaction_complete"


# ---------------------------------------------------------------------------
# δ: the transition table
# Key = (current state, input symbol), Value = next state.
# Only the 8 "real" transitions are listed; every other pair is a self-loop
# (handled in KioskDFA.transition).
# ---------------------------------------------------------------------------
TRANSITIONS = {
    (State.IDLE, InputSymbol.MOVIE_SELECTED): State.MOVIE_SELECTED,
    (State.MOVIE_SELECTED, InputSymbol.SEATS_CHOSEN): State.SEATS_CHOSEN,
    (State.SEATS_CHOSEN, InputSymbol.PAYMENT_MADE): State.PAYMENT_PROCESSED,
    (State.SEATS_CHOSEN, InputSymbol.SEATS_UNAVAILABLE): State.ERROR_DETECTED,
    (State.SEATS_CHOSEN, InputSymbol.PAYMENT_FAILED): State.ERROR_DETECTED,
    (State.ERROR_DETECTED, InputSymbol.ERROR_RESOLVED): State.SEATS_CHOSEN,
    (State.PAYMENT_PROCESSED, InputSymbol.TICKET_DISPENSED): State.TICKET_DISPENSED,
    (State.TICKET_DISPENSED, InputSymbol.TRANSACTION_COMPLETE): State.IDLE,
}


class KioskDFA:
    """The movie kiosk DFA, built from the 5-tuple (Q, Σ, δ, q0, F)."""

    def __init__(self):
        """Set up the 5-tuple and start in the initial state q0."""
        self.states = set(State)                 # Q
        self.alphabet = set(InputSymbol)         # Σ
        self.transitions = TRANSITIONS           # δ
        self.start_state = State.IDLE            # q0
        self.accepting_states = {                # F
            State.IDLE,
            State.TICKET_DISPENSED,
        }

        self.current_state = self.start_state
        self.history = []  # list of (from_state, symbol, to_state) steps

    def transition(self, symbol):
        """
        Read one input symbol and move to the next state.

        Returns the new current state.
        Raises InvalidTransitionError if the symbol is not in Σ at all.
        If the (state, symbol) pair is not in the table, the DFA stays
        in the same state (self-loop).
        """
        # Inputs outside the alphabet are not valid DFA input at all
        if symbol not in self.alphabet:
            raise InvalidTransitionError(f"'{symbol}' is not in the input alphabet")

        from_state = self.current_state

        # .get(key, default): use the table if the pair exists,
        # otherwise stay in the current state
        to_state = self.transitions.get((from_state, symbol), from_state)

        self.current_state = to_state
        self.history.append((from_state, symbol, to_state))
        return to_state

    def is_valid_input(self, symbol):
        """Return True if the symbol causes a real (non-self-loop) transition."""
        return (self.current_state, symbol) in self.transitions

    def get_valid_inputs(self):
        """Return the list of symbols that cause a real transition from here."""
        return [sym for (state, sym) in self.transitions if state == self.current_state]

    def is_accepting(self):
        """Return True if the current state is in F."""
        return self.current_state in self.accepting_states

    def reset(self):
        """Return to the start state and clear the history."""
        self.current_state = self.start_state
        self.history = []

    def get_history(self):
        """Return the list of (from_state, symbol, to_state) steps taken."""
        return self.history


# ---------------------------------------------------------------------------
# Quick self-test: run `python dfa.py` to see a full transaction
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    dfa = KioskDFA()
    test_inputs = [
        InputSymbol.MOVIE_SELECTED,
        InputSymbol.SEATS_CHOSEN,
        InputSymbol.PAYMENT_FAILED,        # error
        InputSymbol.ERROR_RESOLVED,        # recover
        InputSymbol.PAYMENT_MADE,
        InputSymbol.MOVIE_SELECTED,        # invalid here -> ignored
        InputSymbol.TICKET_DISPENSED,
        InputSymbol.TRANSACTION_COMPLETE,
    ]

    print(f"Start: {dfa.current_state.value}")
    for symbol in test_inputs:
        before = dfa.current_state
        after = dfa.transition(symbol)
        note = "" if before != after else "   (ignored)"
        print(f"{before.value:18} --{symbol.value}--> {after.value}{note}")

    print(f"Final state: {dfa.current_state.value}")
    print(f"Accepted: {dfa.is_accepting()}")