# How to write a page that Tariq can follow

The program `night.py` plays Tariq. It does what the page says, line by line, and nothing else. A person can read the same page.

| Line | What Tariq does |
|---|---|
| `STEP 1` | Nothing. It is a place that `GO TO 1` can jump to |
| `LOOK: map` | Looks at one thing and reads what it says |
| `IF blank: GO TO 2` | If the last look said "blank", does what stands after the colon |
| `IF anything else: STOP` | Fits every reading that no line above it has named |
| `DO: restart printer` | Does one repair |
| `GO TO 2` | Goes on at step 2 |
| `STOP` | Goes back to bed |
| `WAKE THE LEAD` | Calls the team lead |
| `WHY: ...` | Nothing. It tells a person the reason, and costs no time |

Tariq reads the `IF` lines under a `LOOK` together, and follows the first one that fits. If that line does not send Tariq away, the next line is the one below all the `IF` lines.

If no `IF` line fits, or if the page ends without `STOP`, Tariq wakes the lead. So give each `LOOK` a line for every answer. If there is nothing to repair, send Tariq on with `GO TO`.

## A page from another service

A hiking app shows maps. Some nights, the maps stay blank.

    # When the maps are blank

    STEP 1
    LOOK: map maker
    IF does not answer: DO: restart map maker
    IF answers: GO TO 2
    LOOK: map
    IF shows: STOP
    IF blank: GO TO 2
    WHY: The map maker can answer and still draw nothing.

    STEP 2
    WAKE THE LEAD

The words of your own service, and what they cost, stand in `service_card.md`.

`python3 night.py check` tells you which lines Tariq cannot follow. It does not tell you if the page is a good one.
