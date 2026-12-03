# undo

Puts back every file the last run changed, from the snapshot taken at its start, and removes files that run created. Touches nothing else.

1. `python SKILL_DIR/scripts/guard.py status` → show the user the list of files that would change back (short list; "and N more" past 15).
2. Ask once to confirm. Then `python SKILL_DIR/scripts/guard.py restore --all`.
3. `ledger.py add --phase undo --tier lead --status ok`. One-line confirmation.
