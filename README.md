# Movie Ticketing Kiosk DFA
CS3110 group project: a movie ticketing kiosk modeled as a Deterministic Finite Automaton (DFA) in Python.

## Team & File Ownership
| Role | Member | Files |
|---|---|---|
| A: DFA Core + Integration | Chris | `dfa.py`, `errors.py`, `kiosk.py` |
| B: Movies, Seats + CLI | Ryan Simpson | `movies.py`, `cli.py`, `main.py` |
| C: Payments + Error Recovery | [Group Member 2] | `payment.py` |
| Everyone | | `tests.py` (your own scenarios) |

**Rule:** Only edit your own files. If you need a change in someone else's file, ask the owner.

## DFA Design (5-Tuple)
- **Q** = { Idle, Movie_Selected, Seats_Chosen, Payment_Processed, Ticket_Dispensed, Error_Detected }
- **Σ** = { movie_selected, seats_chosen, payment_made, seats_unavailable, payment_failed, error_resolved, ticket_dispensed, transaction_complete }
- **q₀** = Idle
- **F** = { Idle, Ticket_Dispensed }

## Transition Table (δ)
| Current State | Input | Next State |
|---|---|---|
| Idle | movie_selected | Movie_Selected |
| Movie_Selected | seats_chosen | Seats_Chosen |
| Seats_Chosen | payment_made | Payment_Processed |
| Seats_Chosen | seats_unavailable | Error_Detected |
| Seats_Chosen | payment_failed | Error_Detected |
| Error_Detected | error_resolved | Seats_Chosen |
| Payment_Processed | ticket_dispensed | Ticket_Dispensed |
| Ticket_Dispensed | transaction_complete | Idle |
| Any state | any other input | Same state (input ignored) |

## Design Decisions
1. **Total δ:** Any undefined (state, input) pair loops back to the same state. The kiosk ignores invalid actions instead of crashing or getting stuck in a trap state.
2. **`transaction_complete` added to Σ:** Replaces the spec's "-" transition, since a DFA can't change state without reading an input.
3. **Seats are chosen, then checked:** `seats_chosen` is sent as soon as the user enters seats, and availability is checked after. This way a taken seat is detected in Seats_Chosen, where `seats_unavailable` leads to Error_Detected. After `error_resolved`, the kiosk is back in Seats_Chosen and asks for new seats.
4. **No cancel option:** Not required, so we left it out to keep things simple.

## Module Contract (who produces which DFA input)
| Input Symbol | Produced when | Owner |
|---|---|---|
| movie_selected | User picks a movie | B |
| seats_chosen | User enters seats (availability is checked next) | B |
| seats_unavailable | `SeatMap.reserve()` raises `SeatUnavailableError` | B |
| payment_made | `PaymentProcessor.process()` succeeds | C |
| payment_failed | `PaymentProcessor.process()` raises `PaymentFailedError` | C |
| error_resolved | User picks a recovery option | A + C |
| ticket_dispensed | Ticket and change are printed | A + C |
| transaction_complete | Transaction finishes, kiosk resets | A |

All transitions are sent through `Kiosk.send()` in `kiosk.py`.

## Notes
- Store all money as **integer cents** (e.g. $12.50 = `1250`) to avoid float rounding errors.
- Custom exceptions live in `errors.py`. Import them from there.
- `format_money(cents)` in `movies.py` turns cents into `$10.50`. Reuse it instead of writing another one.

## Setup (one time)
1. Install Git and Python (python.org, check **"Add python.exe to PATH"**)
2. Set your Git identity:
   `git config --global user.name "Your Name"`
   `git config --global user.email "your-github-email"`
3. Clone the repo: `git clone https://github.com/cklam48/movie-kiosk-dfa.git`
4. Open the folder in VS Code: `cd movie-kiosk-dfa` then `code .`

## How to Run
- Run the kiosk: `py src/main.py`
- Run all tests: `py -m unittest discover -s tests -v`
- Test the DFA alone: `py src/dfa.py`

> **Windows note:** If `python` opens the Microsoft Store, use `py` instead.

## Git Workflow
1. `git pull`: **always do this first**
2. Edit your files
3. `git add <your files>`
4. `git commit -m "what you changed"`
5. `git push`