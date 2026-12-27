"""All commands of the project, except the release. README.md shows how to type them."""
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import player

HERE = Path(__file__).resolve().parent
PAGE = HERE / "my_page.md"


def stop(text):
    sys.exit(text)


def start():
    """Make the folder app/ with the history of the service."""
    app, box = HERE / "app", HERE / "versions.zip"
    if app.exists():
        stop("The folder app/ is there already. You are ready.")
    with zipfile.ZipFile(box) as z:
        names = z.namelist()
        numbers = sorted({n.split("/")[0] for n in names if "/" in n})

        def unpack(number):
            for n in names:
                if n.startswith(number + "/") and not n.endswith("/"):
                    to = app / n.split("/", 1)[1]
                    to.parent.mkdir(parents=True, exist_ok=True)
                    to.write_bytes(z.read(n))

        def history():
            git = ["git", "-C", str(app), "-c", "user.name=Lullaby team", "-c", "user.email=team@example.com",
                   "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", "-c", "core.autocrlf=false"]
            app.mkdir()
            subprocess.run(git + ["init", "-q"], check=True)
            for number in numbers:
                for old in app.iterdir():
                    if old.name != ".git":
                        shutil.rmtree(old) if old.is_dir() else old.unlink()
                unpack(number)
                said = z.read(f"message_{number}.txt").decode("utf-8").strip()
                subprocess.run(git + ["add", "-A"], check=True)
                subprocess.run(git + ["commit", "-q", "-m", f"Version {number}: {said}"], check=True)
                subprocess.run(git + ["tag", f"v{number}"], check=True)

        try:
            # On some computers, git is there but does not work. Then this first line fails.
            subprocess.run(["git", "--version"], check=True, capture_output=True)
            history()
            print("Git has the versions " + ", ".join("v" + n for n in numbers) + " in the folder app/.")
        except (OSError, subprocess.CalledProcessError):
            shutil.rmtree(app, ignore_errors=True)
            unpack(numbers[-1])
            (HERE / "compare_41_42.txt").write_bytes(z.read("compare_41_42.txt"))
            print("Git does not work here. app/ holds version 42, and compare_41_42.txt shows what changed from 41 to 42.")
    print("You are ready.")


def page_at(args):
    page = Path(args[0]) if args else PAGE
    if not page.exists():
        stop(f"I cannot find the page {page}.")
    return page.read_text(encoding="utf-8")


def number_of(args):
    have = player.nights()
    if not args or not args[0].isdigit() or int(args[0]) not in have:
        stop("Which night? You have: " + ", ".join(map(str, have)))
    return int(args[0])


def hand(args):
    """You are Tariq. Type one line at a time."""
    night = player.Night(number_of(args))
    print(f"\n{night.data['story']}\nYou are Tariq. Type one order at a time, or WORDS to see the orders. Type END to stop.")
    while True:
        try:
            order = input(f"minute {night.minute:>2} > ").strip()
        except EOFError:
            break
        if not order:
            continue
        if order.lower() == "end":
            break
        if order.lower() == "words":
            print("LOOK: " + ", ".join(night.words["look"]) + "\nDO: " + ", ".join(night.words["do"]) + "\nSTOP\nWAKE THE LEAD")
            continue
        if order.lower().startswith("go to"):
            print("You have no steps to go to. Type a LOOK or a DO.")
            continue
        kind, _, said = night.follow(order)
        print(f"            {said}")
        if kind in ("stop", "lead"):
            break
    print(player.result(night))


def play(args):
    if not args or args[0] != "all":
        n = number_of(args)
        print(player.result(player.play(page_at(args[1:]), n)))
        return
    text = page_at(args[1:])
    done = [(n, player.play(text, n)) for n in player.nights()]
    print("\nAll nights")
    for n, night in done:
        print(f"  night {n}: {player.result(night)}")
    lost = sum(night.state["lists"] != "kept" for _, night in done)
    print(f"{sum(night.counts() for _, night in done)} of {len(done)} nights count. Nights with lost song lists: {lost}.")


def check(args):
    text = page_at(args)
    if not player.read(text)[0]:
        stop("There is no line on this page that Tariq can follow yet.")
    found = player.form(text)
    print("\n".join(found) if found else "Tariq can follow every line. This says nothing about where the lines lead.")


def open_part(args):
    n = args[0] if args else ""
    box = HERE / f"part_{n}_open_after_part_{int(n) - 1}.zip" if n in ("4", "5") else None
    if box is None:
        stop("Type open 4 or open 5.")
    kept = HERE / f"page_{int(n) - 3}.md"
    if not kept.exists():
        shutil.copy(PAGE, kept)
        print(f"Your page of today is kept as {kept.name}. Go on in my_page.md.")
    with zipfile.ZipFile(box) as z:
        z.extractall(HERE)
        print("New here: " + ", ".join(x for x in z.namelist() if not x.startswith("hints") and x != "service.json"))


def hint(args):
    f = HERE / "hints" / f"part_{args[0] if args else ''}.txt"
    if not f.exists():
        stop("Type hint and the number of a part that is open, such as hint 1.")
    hints = f.read_text(encoding="utf-8").split("\n---\n")
    used = HERE / "hints_used.txt"
    seen = used.read_text(encoding="utf-8").split() if used.exists() else []
    n = min(seen.count(args[0]), len(hints) - 1)
    print(f"Part {args[0]}, hint {n + 1} of {len(hints)}\n{hints[n].strip()}")
    used.write_text(" ".join(seen + [args[0]]), encoding="utf-8")


def logbook(args):
    text = (HERE / "logbook.md").read_text(encoding="utf-8")
    parts = text.split("\n## Part ")[1:]
    mine = [p for p in parts if args and p.startswith(args[0])]
    if not mine:
        stop("Type logbook and the number of a part, such as logbook 1.")
    body = mine[0].split("\n", 1)[1].strip()
    print(body + f"\n\n({len(body)} characters. The box takes 3,000.)")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    commands = {"start": lambda a: start(), "hand": hand, "play": play, "check": check, "open": open_part,
                "hint": hint, "logbook": logbook}
    name, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if name not in commands:
        stop("The commands are: " + ", ".join(commands) + ". README.md explains them.")
    commands[name](rest)
