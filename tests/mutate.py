"""
tests/mutate.py
Mutation test of tests/cases.txt:    py tests/mutate.py

Makes every possible one-cell change to δ (each of the 48 cells redirected to
each of the 5 other states, 240 broken machines) and checks whether at least
one test string notices, i.e. ends in a different state or verdict.
A mutant nobody notices "survives"; the survivors show what the test strings
cannot see. Saved by tests/run_scenarios.py as results/mutation.txt.
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS.parent / "src"))
sys.path.insert(0, str(TESTS))

import dfa                     # noqa: E402
import run_tests               # noqa: E402
from dfa import State, InputSymbol   # noqa: E402

start, accepting, real = dfa.load_model()
cases = list(run_tests.parse_cases(TESTS / "cases.txt"))
original_loader = dfa.load_model


def detected(mutant):
    """True if some test string gives a different result on the mutated δ."""
    dfa.load_model = lambda *args: (start, accepting, mutant)
    try:
        return any(run_tests.run_case(symbols) != (state, result)
                   for symbols, state, result, _ in cases)
    finally:
        dfa.load_model = original_loader


totals = {"listed": [0, 0], "self-loop": [0, 0]}   # kind -> [mutants, detected]
survivors = []
for q in State:
    for a in InputSymbol:
        kind = "listed" if (q, a) in real else "self-loop"
        current = real.get((q, a), q)
        for other in State:
            if other == current:
                continue
            mutant = dict(real)
            mutant[(q, a)] = other
            totals[kind][0] += 1
            if detected(mutant):
                totals[kind][1] += 1
            else:
                survivors.append(f"delta({q.value}, {a.value}) = {other.value}")

for kind, (made, caught) in totals.items():
    print(f"{kind:9} cells: {made} mutants, {caught} detected")
made = sum(t[0] for t in totals.values())
caught = sum(t[1] for t in totals.values())
print(f"total:           {made} mutants, {caught} detected ({100 * caught / made:.1f}%)")
print(f"\nSurviving mutants ({len(survivors)}): a later symbol in every string that")
print("uses the changed cell leads back to the expected final state.")
for line in survivors:
    print(f"  {line}")
