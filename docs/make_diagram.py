"""
docs/make_diagram.py
Draws the state diagram straight from the model, so it always agrees with
model/transitions.csv:    py docs/make_diagram.py

Writes docs/state_diagram.dot (Graphviz source). If Graphviz is installed
(the `dot` command), it also renders docs/state_diagram.pdf and .svg.

Every one of the 6 x 8 = 48 transitions is drawn: parallel symbols between
the same two states share one edge, and self-loops are drawn too.
"""

import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

DOCS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOCS.parent / "src"))

from dfa import KioskDFA, State, InputSymbol   # noqa: E402

# Short codes for the symbols, defined in Table I of the report
ABBREVIATION = {
    InputSymbol.MOVIE_SELECTED: "ms",
    InputSymbol.SEATS_CHOSEN: "sc",
    InputSymbol.PAYMENT_MADE: "pm",
    InputSymbol.SEATS_UNAVAILABLE: "su",
    InputSymbol.PAYMENT_FAILED: "pf",
    InputSymbol.ERROR_RESOLVED: "er",
    InputSymbol.TICKET_DISPENSED: "td",
    InputSymbol.TRANSACTION_COMPLETE: "tc",
}

# q-label and a short meaning shown under each state's name
LABEL = {
    State.IDLE: ("q0", "Idle", "awaiting customer"),
    State.MOVIE_SELECTED: ("q1", "Movie_Selected", "awaiting seats"),
    State.SEATS_CHOSEN: ("q2", "Seats_Chosen", "awaiting payment"),
    State.PAYMENT_PROCESSED: ("q3", "Payment_Processed", "printing ticket"),
    State.TICKET_DISPENSED: ("q4", "Ticket_Dispensed", "sale finished"),
    State.ERROR_DETECTED: ("q5", "Error_Detected", "showing recovery"),
}


def build_dot():
    dfa = KioskDFA()
    edges = defaultdict(list)          # (from, to) -> [symbol codes]
    for state in State:
        for symbol in InputSymbol:
            to = dfa.transitions.get((state, symbol), state)
            edges[(state, to)].append(ABBREVIATION[symbol])

    lines = [
        "digraph KioskDFA {",
        '  rankdir=LR; nodesep=0.45; ranksep=0.7;',
        '  node [fontname="Times-Roman", fontsize=10.5, width=1.6, fixedsize=true];',
        '  edge [fontname="Times-Roman", fontsize=10, arrowsize=0.7];',
        '  start [shape=none, label="start", width=0.5];',
    ]
    for state in State:
        q, name, meaning = LABEL[state]
        shape = "doublecircle" if state in dfa.accepting_states else "circle"
        lines.append(f'  {q} [shape={shape}, label=<<B>{q}</B><BR/>{name.replace("_", " ")}'
                     f'<BR/><FONT POINT-SIZE="9"><I>{meaning}</I></FONT>>];')
    lines.append(f"  start -> {LABEL[dfa.start_state][0]};")
    for (frm, to), codes in edges.items():
        label = ", ".join(codes)
        if frm == to and len(codes) > 4:            # wrap long self-loop labels
            label = ", ".join(codes[:4]) + ",\\n" + ", ".join(codes[4:])
        port = ' headport=n, tailport=n' if frm == to else ""
        lines.append(f'  {LABEL[frm][0]} -> {LABEL[to][0]} [label="{label}"{port}];')
    lines.append("}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    dot_file = DOCS / "state_diagram.dot"
    dot_file.write_text(build_dot(), encoding="utf-8")
    print(f"wrote {dot_file.relative_to(DOCS.parent)}")
    if shutil.which("dot"):
        for fmt in ("pdf", "svg"):
            out = DOCS / f"state_diagram.{fmt}"
            subprocess.run(["dot", f"-T{fmt}", str(dot_file), "-o", str(out)], check=True)
            print(f"wrote {out.relative_to(DOCS.parent)}")
    else:
        print("Graphviz not found; install it to render the .dot file")
