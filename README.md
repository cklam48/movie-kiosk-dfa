# Movie Ticketing Kiosk DFA

## 1. What the project is

A movie ticketing kiosk modeled as a Deterministic Finite Automaton (DFA), written in Python for CS3110 (Formal Languages and Automata), Project 1. A customer picks a movie, chooses seats, and pays by cash, card, or e-wallet. The kiosk gives change in bills and coins, detects taken seats and failed payments, and offers ways to recover. Every step of the kiosk is a transition of the DFA, and the DFA itself is stored as data in `model/` so it can be checked against the report.

**The 5-tuple** (stored in `model/dfa.json` and `model/transitions.csv`):

- **Q** = { Idle, Movie_Selected, Seats_Chosen, Payment_Processed, Ticket_Dispensed, Error_Detected }
- **Σ** = { movie_selected, seats_chosen, payment_made, seats_unavailable, payment_failed, error_resolved, ticket_dispensed, transaction_complete }
- **q₀** = Idle
- **F** = { Idle, Ticket_Dispensed }
- **δ** = the 8 rows of `model/transitions.csv`. Any (state, input) pair not listed there is a self-loop, so δ is total.

### Repository layout

| Path | Contents |
|---|---|
| `src/` | The kiosk: `dfa.py` (walks the model), `kiosk.py` (drives the DFA), `movies.py`, `payment.py`, `cli.py`, `errors.py`, `main.py` |
| `model/` | The machine as data: `dfa.json` (Q, Σ, q₀, F) and `transitions.csv` (δ, one row per transition, same order as the report's transition table) |
| `tests/` | `cases.txt` (DFA input strings and expected results), `test_kiosk.py` (unit and integration tests), `run_tests.py` (runs both), `minimize.py` (table filling), `mutate.py` (mutation test), `run_scenarios.py` (regenerates `results/`) |
| `results/` | Raw output behind the report: `test_results.txt`, `minimization.txt`, `mutation.txt`, and one file per kiosk session in `scenarios/` |
| `docs/` | `report.pdf`, its LaTeX source `report.tex`, and the state diagram source (`make_diagram.py`, `state_diagram.dot`) |

### Team

| Member | Role | Files |
|---|---|---|
| Chris Lam | DFA core, integration, README, report | `dfa.py`, `errors.py`, `kiosk.py`, `model/` |
| Ryan Simpson | Movies, seats, command-line interface | `movies.py`, `cli.py`, `main.py` |
| Jairon Caicedo | Payments and change | `payment.py` |
| Everyone | Tests for their own module | `tests/` |

## 2. Prerequisites

- **Python 3.13 or newer.** Tested on Python 3.14.7 (Windows 11) and Python 3.13 (Linux). Check with `py --version` on Windows or `python3 --version` on macOS/Linux.
- **Git**, to clone the repository.
- No third-party packages. Everything uses the Python standard library.
- Optional, only to rebuild the figure and the report: Graphviz (`dot`) and a LaTeX distribution with `pdflatex`.

> On Windows the commands below use `py`. On macOS and Linux, replace `py` with `python3`.

## 3. Build

There is nothing to compile or install. Clone the repository and move into it:

```
git clone https://github.com/cklam48/movie-kiosk-dfa.git
cd movie-kiosk-dfa
```

All commands below are run from this folder.

## 4. Run on one input

**The DFA on one input string.** Give the input symbols as arguments. The program prints every transition, the final state, and whether the string is accepted:

```
py src/dfa.py movie_selected seats_chosen payment_made ticket_dispensed
```

Expected output:

```
Input: movie_selected seats_chosen payment_made ticket_dispensed
Start: Idle
Idle               --movie_selected--> Movie_Selected
Movie_Selected     --seats_chosen--> Seats_Chosen
Seats_Chosen       --payment_made--> Payment_Processed
Payment_Processed  --ticket_dispensed--> Ticket_Dispensed
Final state: Ticket_Dispensed
Accepted: True
```

**The full kiosk**, interactively:

```
py src/main.py
```

For one card purchase, type `1` (buy tickets), `1` (first movie), `A1, A2` (seats), `2` (card), then `2` to quit. The kiosk prints `[DFA: <state>]` after every transition. Cards and e-wallets are declined 20% of the time at random, so a run may take a recovery path.

## 5. Reproduce the report's tables

Run all tests (29 DFA strings from `tests/cases.txt`, then 26 unit and integration tests):

```
py tests/run_tests.py
```

The last line should read `ALL TESTS PASSED`, and the line above the test count should read `Cells of δ exercised: 48/48`.

Regenerate everything in `results/`:

```
py tests/run_scenarios.py
```

This plays seven scripted customers through the real kiosk and saves each screen to `results/scenarios/`, then reruns the tests, the minimization, and the mutation test and saves their output. Random declines are replaced by fixed values (0.1 = declined, 0.9 = approved), so every run produces the same files. Running `git diff results/` afterwards should show no changes except the test timing line.

| Report table or figure | Reproduced from |
|---|---|
| Table II, transition function δ | `model/transitions.csv` (bold cells); `py tests/minimize.py` prints all 48 cells |
| Fig. 1, state diagram | `py docs/make_diagram.py` (needs Graphviz) → `docs/state_diagram.pdf` |
| Table III, table-filling run | `results/minimization.txt` (`py tests/minimize.py`) |
| Table IV, test strings | `results/test_results.txt` (`py tests/run_tests.py`) |
| Tables V and VI, kiosk sessions and malformed input | `results/scenarios/*.txt` (`py tests/run_scenarios.py`) |
| Table VII, mutation test | `results/mutation.txt` (`py tests/mutate.py`) |

The report itself is `docs/report.pdf`, built from `docs/report.tex` with the official IEEE class file `docs/IEEEtran.cls`: run `pdflatex report.tex` twice inside `docs/`.
