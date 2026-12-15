"""
tests/minimize.py
Runs the table-filling algorithm on the DFA in model/ and prints the result:
    py tests/minimize.py

1. Prints the complete transition table: all |Q| x |Σ| cells, self-loops included
2. Checks every state is reachable from q0
3. Fills the table of state pairs round by round:
     round 0 marks pairs where exactly one state is accepting
     round k marks (p, q) if some symbol a sends it to a pair marked earlier
   Unmarked pairs at the end are indistinguishable and would be merged.
4. For every pair, prints the shortest suffix that separates the two states

Saved by tests/run_scenarios.py as results/minimization.txt.
"""

import itertools
import sys
from collections import deque
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from dfa import KioskDFA, State, InputSymbol   # noqa: E402

dfa = KioskDFA()
STATES = list(State)            # in the order they are declared: Q
SYMBOLS = list(InputSymbol)     # Σ


def delta(state, symbol):
    """δ(state, symbol) with the self-loop rule, exactly as KioskDFA.transition uses it."""
    return dfa.transitions.get((state, symbol), state)


def accepts(state):
    return state in dfa.accepting_states


def name(state):
    return state.value


# ---------------------------------------------------------------------------
# 1. The complete transition table
# ---------------------------------------------------------------------------
print("Complete transition table (every cell; * = listed in model/transitions.csv)")
for state in STATES:
    cells = []
    for symbol in SYMBOLS:
        listed = (state, symbol) in dfa.transitions
        cells.append(f"{symbol.value}->{name(delta(state, symbol))}{'*' if listed else ''}")
    print(f"  {name(state)}: " + ", ".join(cells))
listed = len(dfa.transitions)
print(f"Cells: {len(STATES)} x {len(SYMBOLS)} = {len(STATES) * len(SYMBOLS)} "
      f"({listed} listed, {len(STATES) * len(SYMBOLS) - listed} self-loops), none empty\n")

# ---------------------------------------------------------------------------
# 2. Reachability from q0 (breadth-first search)
# ---------------------------------------------------------------------------
reached = {dfa.start_state}
queue = deque([dfa.start_state])
while queue:
    state = queue.popleft()
    for symbol in SYMBOLS:
        nxt = delta(state, symbol)
        if nxt not in reached:
            reached.add(nxt)
            queue.append(nxt)
unreachable = [name(s) for s in STATES if s not in reached]
print(f"Reachable states: {len(reached)} of {len(STATES)}; unreachable: {unreachable or 'none'}\n")

# ---------------------------------------------------------------------------
# 3. Table filling
# ---------------------------------------------------------------------------
pairs = list(itertools.combinations(STATES, 2))
marked = {}                     # pair -> round in which it was marked
for p, q in pairs:
    if accepts(p) != accepts(q):
        marked[(p, q)] = 0


def is_marked(p, q):
    return (p, q) in marked or (q, p) in marked


round_number = 0
while True:
    round_number += 1
    newly = []
    for p, q in pairs:
        if is_marked(p, q):
            continue
        if any(is_marked(delta(p, a), delta(q, a)) for a in SYMBOLS
               if delta(p, a) != delta(q, a)):
            newly.append((p, q))
    if not newly:
        break
    for pair in newly:
        marked[pair] = round_number

# ---------------------------------------------------------------------------
# 4. Shortest distinguishing suffix for each pair (BFS over pairs of states)
# ---------------------------------------------------------------------------
def shortest_suffix(p, q):
    """Return the shortest string w with exactly one of δ*(p, w), δ*(q, w) in F, or None."""
    seen = {(p, q)}
    queue = deque([(p, q, [])])
    while queue:
        a, b, word = queue.popleft()
        if accepts(a) != accepts(b):
            return word
        for symbol in SYMBOLS:
            nxt = (delta(a, symbol), delta(b, symbol))
            if nxt not in seen:
                seen.add(nxt)
                queue.append((*nxt, word + [symbol.value]))
    return None


print("Table filling (round 0 = one state accepting, the other not)")
for p, q in pairs:
    suffix = shortest_suffix(p, q)
    shown = "ε" if suffix == [] else " ".join(suffix)
    status = f"marked in round {marked[(p, q)]}" if (p, q) in marked else "NOT marked"
    print(f"  ({name(p)}, {name(q)}): {status}; distinguishing suffix: {shown}")

unmarked = [(name(p), name(q)) for p, q in pairs if (p, q) not in marked]
print(f"\nPairs: {len(pairs)}; marked: {len(marked)}; indistinguishable: {len(unmarked)}")
print(f"Rounds until no new marks: {round_number - 1} (round {round_number} marked nothing)")
if unmarked:
    print(f"States to merge: {unmarked}")
else:
    print(f"States before: {len(STATES)}; after: {len(STATES)}. The DFA is already minimal.")
