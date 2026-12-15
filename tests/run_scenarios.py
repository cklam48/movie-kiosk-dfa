"""
tests/run_scenarios.py
Regenerates every file in results/:   py tests/run_scenarios.py

1. Plays each scenario below through the real kiosk (main.main()), typing the
   listed answers for the user and saving the screen output to
   results/scenarios/<name>.txt
2. Runs tests/run_tests.py and saves its output to results/test_results.txt
3. Runs tests/minimize.py and saves its output to results/minimization.txt
4. Runs tests/mutate.py and saves its output to results/mutation.txt

Card and e-wallet declines are random in the real kiosk (20%). Here each
scenario lists the "dice rolls" to use instead: a roll below 0.2 declines the
payment and a roll of 0.2 or above approves it. That makes every run
identical, so the saved results can be reproduced exactly.
"""

import builtins
import contextlib
import io
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import main  # noqa: E402  (import after the path fix)

DECLINE, APPROVE = 0.1, 0.9

# name: (what the user types, in order;  dice rolls for card/e-wallet payments)
SCENARIOS = {
    "01_card_purchase": (
        ["1", "1", "A1, A2", "2", "2"],
        [APPROVE]),
    "02_cash_with_change": (
        ["1", "2", "B3, B4", "1", "30", "2"],
        []),
    "03_insufficient_cash_then_retry": (
        ["1", "3", "C5", "1", "10", "1", "1", "20", "2"],
        []),
    "04_declined_card_then_retry": (
        ["1", "1", "D1", "2", "1", "2", "2"],
        [DECLINE, APPROVE]),
    "05_declined_card_then_repick_seats": (
        ["1", "4", "A1", "2", "2", "A2", "2", "2"],
        [DECLINE, APPROVE]),
    "06_seat_taken_then_repick": (
        ["1", "2", "B2", "3", "1", "2", "B2", "1", "B3", "3", "2"],
        [APPROVE, APPROVE]),
    "07_invalid_inputs": (
        ["5", "x", "1", "0", "abc", "1", "Z9", "A1, A1", "", "a9", "E8",
         "7", "1", "abc", "-5", "10.555", "0", "15", "2"],
        []),
}


def run_scenario(answers, rolls):
    """Run the kiosk once with scripted answers and dice rolls. Return the screen text."""
    answers = iter(answers)
    rolls = iter(rolls)

    def fake_input(prompt=""):
        # Echo the answer after the prompt, the way it looks when a person types it
        answer = next(answers)
        print(prompt + answer)
        return answer

    screen = io.StringIO()
    with contextlib.redirect_stdout(screen), \
            patch.object(builtins, "input", fake_input), \
            patch("payment.random.random", lambda: next(rolls)):
        main.main()   # fresh movies and seat maps every run
    return screen.getvalue()


def main_runner():
    out_dir = ROOT / "results" / "scenarios"
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, (answers, rolls) in SCENARIOS.items():
        text = run_scenario(answers, rolls)
        (out_dir / f"{name}.txt").write_text(f"$ py src/main.py\n{text}", encoding="utf-8")
        print(f"wrote results/scenarios/{name}.txt")

    # Run the full test suite in a separate process and save exactly what it prints
    tests = subprocess.run([sys.executable, str(ROOT / "tests" / "run_tests.py")],
                           capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    (ROOT / "results" / "test_results.txt").write_text(
        "$ py tests/run_tests.py\n" + tests.stdout + tests.stderr, encoding="utf-8")
    print("wrote results/test_results.txt")

    for script, out in (("minimize.py", "minimization.txt"), ("mutate.py", "mutation.txt")):
        run = subprocess.run([sys.executable, str(ROOT / "tests" / script)],
                             capture_output=True, text=True, encoding="utf-8",
                             env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        (ROOT / "results" / out).write_text(
            f"$ py tests/{script}\n" + run.stdout + run.stderr, encoding="utf-8")
        print(f"wrote results/{out}")

    print("tests passed" if tests.returncode == 0 else "TESTS FAILED, see results/test_results.txt")


if __name__ == "__main__":
    main_runner()
