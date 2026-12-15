"""
dfa.py
DFA core for the Movie Ticketing Kiosk.
Defines the 5-tuple (Q, Σ, δ, q0, F) and the logic to move between states.
δ, q0 and F are loaded from the files in model/, so the machine itself is
data and this file only walks it.

Design decision: δ is a total function. Any (state, input) pair not listed
in the transition table loops back to the same state, so invalid actions
are ignored instead of crashing the kiosk or trapping it in a dead state.
"""

import csv
import json
from enum import Enum
from pathlib import Path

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
# Loading the model
# The 5-tuple lives in model/ as data, not as Python code:
#   model/dfa.json         Q, Σ, q0, F
#   model/transitions.csv  δ, one row per transition (matches Table I)
# Any (state, input) pair not in the CSV is a self-loop (see transition()).
# ---------------------------------------------------------------------------
MODEL_DIR = Path(__file__).resolve().parent.parent / "model"


def load_model(model_dir=MODEL_DIR):
    """
    Read the 5-tuple from model/ and return (start_state, accepting_states, transitions).

    Checks the files against the State and InputSymbol enums, so the code
    and the model can never silently disagree. Raises ValueError if they do.
    """
    with open(model_dir / "dfa.json", encoding="utf-8") as f:
        spec = json.load(f)

    # Q and Σ in the file must be exactly the states and symbols the code knows
    if set(spec["states"]) != {s.value for s in State}:
        raise ValueError("model/dfa.json 'states' does not match the State enum")
    if set(spec["alphabet"]) != {a.value for a in InputSymbol}:
        raise ValueError("model/dfa.json 'alphabet' does not match the InputSymbol enum")

    # State("Idle") looks up the enum member by its value, like valueOf() in Java
    start_state = State(spec["start_state"])
    accepting_states = {State(name) for name in spec["accepting_states"]}

    transitions = {}
    with open(model_dir / spec["transitions_file"], encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (State(row["current_state"]), InputSymbol(row["input"]))
            if key in transitions:
                # Two rows for the same (state, input) would make δ non-deterministic
                raise ValueError(f"duplicate transition for {row['current_state']}, {row['input']}")
            transitions[key] = State(row["next_state"])

    return start_state, accepting_states, transitions


class KioskDFA:
    """The movie kiosk DFA, built from the 5-tuple (Q, Σ, δ, q0, F)."""

    def __init__(self):
        """Set up the 5-tuple and start in the initial state q0."""
        start_state, accepting_states, transitions = load_model()
        self.states = set(State)                 # Q
        self.alphabet = set(InputSymbol)         # Σ
        self.transitions = transitions           # δ  (from model/transitions.csv)
        self.start_state = start_state           # q0 (from model/dfa.json)
        self.accepting_states = accepting_states # F  (from model/dfa.json)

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
# Run the DFA on one input string from the command line:
#   py src/dfa.py movie_selected seats_chosen payment_made
# With no arguments it runs a built-in example that includes an error and
# an ignored (self-loop) input.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys

    example = ["movie_selected", "seats_chosen", "payment_failed", "error_resolved",
               "payment_made", "movie_selected", "ticket_dispensed", "transaction_complete"]
    words = sys.argv[1:] or example

    dfa = KioskDFA()
    print(f"Input: {' '.join(words)}")
    print(f"Start: {dfa.current_state.value}")
    for word in words:
        try:
            symbol = InputSymbol(word)     # look up the symbol by its value
        except ValueError:
            print(f"Rejected: '{word}' is not in the input alphabet")
            sys.exit(1)
        before = dfa.current_state
        after = dfa.transition(symbol)
        note = "   (no transition listed: self-loop)" if before == after else ""
        print(f"{before.value:18} --{word}--> {after.value}{note}")

    print(f"Final state: {dfa.current_state.value}")
    print(f"Accepted: {dfa.is_accepting()}")
