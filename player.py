"""Plays Tariq, who is on call tonight. It follows a page line by line, exactly as it is written."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 15   # minutes: a song must be heard by then
UNCLEAR = 4  # minutes for a line that Tariq cannot follow
LEAD = 25    # minutes until Zofia is awake and has repaired it
MORNING = 90


def service():
    """The words that the service knows: what you can look at, and what you can do."""
    return json.loads((HERE / "service.json").read_text(encoding="utf-8"))


def nights():
    return sorted(int(f.stem.split("_")[1]) for f in (HERE / "nights").glob("night_*.json"))


def plain(text):
    return re.sub(r"\s+", " ", text.strip().strip(".\"'`*").lower()).strip()


class Night:
    def __init__(self, number):
        self.data = json.loads((HERE / "nights" / f"night_{number}.json").read_text(encoding="utf-8"))
        self.words = service()
        first = {thing: says[0] for thing, says in self.words["look"].items()}
        self.state = {**first, "lists": "kept", **self.data["state"]}
        self.minute = 0
        self.heard = None

    def look(self, thing):
        self.minute += 1
        if thing == "song" and self.state["song"] == "plays" and self.heard is None:
            self.heard = self.minute
        return self.state[thing]

    def do(self, action):
        self.minute += self.words["do"][action]
        for rule in self.data["rules"].get(action, []):
            if all(self.state[k] == v for k, v in rule["if"].items()):
                self.state.update(rule["then"])
                return rule.get("say", "done")
        return "done"

    def wake(self):
        self.minute += LEAD
        if self.heard is None:
            self.heard = self.minute

    def counts(self):
        return self.heard is not None and self.heard <= LIMIT and self.state["lists"] == "kept"

    def follow(self, text):
        """Follow one order. Gives back (kind, reading or step, what to print)."""
        m = re.match(r"(?i)look\s*:?\s*(?:at\s+)?(?:the\s+)?(.+)$", text)
        if m and plain(m[1]) in self.words["look"]:
            reading = self.look(plain(m[1]))
            return "look", reading, f'it says "{reading}"'
        m = re.match(r"(?i)do\s*:?\s*(.+)$", text)
        if m and plain(m[1]) in self.words["do"]:
            return "do", None, self.do(plain(m[1]))
        m = re.match(r"(?i)go to\s*(?:step\s*)?(\d+)\W*$", text)
        if m:
            return "go", int(m[1]), f"goes to step {m[1]}"
        if re.match(r"(?i)stop\W*$", text):
            return "stop", None, "goes back to bed"
        if re.match(r"(?i)wake the lead\W*$", text):
            self.wake()
            return "lead", None, "Zofia is awake and repairs it"
        self.minute += UNCLEAR
        return "unclear", None, "I do not know what this means. I try to find out"


def read(text):
    """Turn a page into lines that can be followed, and note where each step begins."""
    lines, steps = [], {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"^\s*[-*]\s+", "", raw).strip().strip("*`").strip()
        if not line or line.startswith(("#", "```")) or re.match(r"(?i)why\b", line):
            continue
        m = re.match(r"(?i)step\s*(\d+)\W*$", line)
        if m:
            steps[int(m[1])] = len(lines)
            continue
        m = re.match(r"(?i)if\s+(?:it says\s+)?([^:]+):\s*(.+)$", line)
        lines.append((number, line, plain(m[1]) if m else None, m[2] if m else line))
    return lines, steps


def play(text, number, show=print):
    """Follow the page through one night."""
    lines, steps = read(text)
    night = Night(number)
    show(f"\nNight {number}. {night.data['story']}")
    show("minute")
    at, reading, moves = 0, None, 0

    def lead(why):
        night.wake()
        show(f"{night.minute:>5}   {why} Tariq wakes the lead. Zofia repairs it")
        return night

    while night.minute < MORNING and moves < 300:
        moves += 1
        if at >= len(lines):
            return lead("The page has no more lines.")
        number_, line, answer, order = lines[at]
        if answer is not None:
            block = at
            while block < len(lines) and lines[block][2] is not None:
                block += 1
            fits = [x for x in lines[at:block] if x[2] in (reading, "anything else")]
            if not fits:
                return lead(f'No IF line here says "{reading}".' if reading else "There is an IF line and no LOOK before it.")
            number_, line, answer, order = fits[0]
            at = block
        else:
            at += 1
        kind, value, said = night.follow(order)
        show(f"{night.minute:>5}   line {number_:<3} {line}  ->  {said}")
        if kind == "look":
            reading = value
        elif kind == "go":
            if value not in steps:
                return lead(f"There is no step {value} on the page.")
            at = steps[value]
        elif kind in ("stop", "lead"):
            return night
    show("        The page goes round in a circle. It is morning now.")
    return night


def result(night):
    if night.heard is None:
        said = "Nobody has heard a song"
    else:
        said = f"First song heard after {night.heard} minutes"
    if night.state["lists"] != "kept":
        said += ". 3,000 song lists are lost"
    return said + (". The night counts." if night.counts() else ". The night does not count.")


def form(text):
    """Look at the form of a page only. Says nothing about whether the page is a good one."""
    lines, steps = read(text)
    words, found, last = service(), [], None
    for number, line, answer, order in lines:
        if answer is not None and last and answer != "anything else" and answer not in words["look"][last]:
            found.append(f'line {number}: "{answer}" is not something that "{last}" can say')
        look = re.match(r"(?i)look\s*:?\s*(?:at\s+)?(?:the\s+)?(.+)$", order)
        act = re.match(r"(?i)do\s*:?\s*(.+)$", order)
        go = re.match(r"(?i)go to\s*(?:step\s*)?(\d+)\W*$", order)
        if look and plain(look[1]) in words["look"]:
            last = plain(look[1])
        elif go:
            if int(go[1]) not in steps:
                found.append(f"line {number}: there is no step {go[1]}")
        elif not (act and plain(act[1]) in words["do"]) and not re.match(r"(?i)(stop|wake the lead)\W*$", order):
            found.append(f"line {number}: Tariq cannot follow this: {line}")
    return found
