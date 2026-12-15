"""
tests/run_tests.py
One command runs every test:   py tests/run_tests.py

Part 1 feeds each line of tests/cases.txt to the DFA and checks the final
state and accept/reject. Part 2 runs the unit and integration tests in
tests/test_kiosk.py. Exits with code 1 if anything fails.
"""

import sys
import unittest
from pathlib import Path

# Print as UTF-8 so ε and Σ work on Windows even when output goes to a file
sys.stdout.reconfigure(encoding="utf-8")

TESTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR.parent / "src"))

from dfa import KioskDFA, InputSymbol   # noqa: E402  (import after the path fix)
from errors import InvalidTransitionError  # noqa: E402


def parse_cases(path):
    """Yield (symbols, expected_state, expected_result, description) for each case line."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            inputs, expected_state, expected_result, description = (
                part.strip() for part in line.split("|"))
            symbols = [] if inputs == "-" else inputs.split()
            yield symbols, expected_state, expected_result, description


def run_case(symbols, cells_used=None):
    """
    Run one input string through a fresh DFA. Return (final_state, result).
    If cells_used is a set, every (state, symbol) cell of δ that was used is added to it.
    """
    dfa = KioskDFA()
    try:
        for text in symbols:
            try:
                symbol = InputSymbol(text)   # look up the symbol by its value
            except ValueError:
                symbol = text                # not in Σ; let the DFA reject it
            if cells_used is not None and symbol in dfa.alphabet:
                cells_used.add((dfa.current_state, symbol))
            dfa.transition(symbol)
    except InvalidTransitionError:
        return "-", "error"
    return dfa.current_state.value, "accept" if dfa.is_accepting() else "reject"


def run_cases(path):
    """
    Run every case in cases.txt and print the test table:
    #, input, expected, actual, pass, what it tests.
    Returns the number of failures.
    """
    print(f"Part 1: DFA cases from tests/{path.name}")
    print("-" * 70)
    failures = 0
    total = 0
    cells_used = set()
    for number, (symbols, expected_state, expected_result, description) in \
            enumerate(parse_cases(path), start=1):
        total += 1
        state, result = run_case(symbols, cells_used)
        ok = (state, result) == (expected_state, expected_result)
        failures += not ok
        print(f"#{number}  input:    {' '.join(symbols) if symbols else 'ε'}")
        print(f"     expected: {expected_state}, {expected_result}")
        print(f"     actual:   {state}, {result}")
        print(f"     pass:     {'PASS' if ok else 'FAIL'}")
        print(f"     tests:    {description}")
    print("-" * 70)
    dfa = KioskDFA()
    all_cells = len(dfa.states) * len(dfa.alphabet)
    listed = sum(1 for cell in cells_used if cell in dfa.transitions)
    print(f"Cells of δ exercised: {len(cells_used)}/{all_cells} "
          f"({listed}/{len(dfa.transitions)} listed transitions, "
          f"{len(cells_used) - listed}/{all_cells - len(dfa.transitions)} self-loops)")
    print(f"{total - failures}/{total} cases passed\n")
    return failures


def run_unit_tests():
    """Run tests/test_kiosk.py and return the number of failures and errors."""
    print("Part 2: unit and integration tests (tests/test_kiosk.py)")
    print("-" * 70)
    suite = unittest.defaultTestLoader.discover(str(TESTS_DIR), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    return len(result.failures) + len(result.errors)


if __name__ == "__main__":
    failed = run_cases(TESTS_DIR / "cases.txt") + run_unit_tests()
    print("\nALL TESTS PASSED" if failed == 0 else f"\n{failed} FAILURE(S)")
    sys.exit(1 if failed else 0)
