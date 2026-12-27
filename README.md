# The lullaby service at night

## Set up

1. Unpack the ZIP into a folder of its own. Open that folder in a text editor such as Visual Studio Code, and open a terminal there.
2. Type `python3 --version`. You need 3.9 or newer. On Windows, type `py -3` in place of `python3`, always.
3. Type `git --version`. If Python or Git is missing, get it from python.org or git-scm.com. On macOS, `xcode-select --install` brings Git.
4. Type `python3 night.py start`. It must end with "You are ready."

**Without Git,** step 4 also gives you `compare_41_42.txt`.

**In the browser:** upload the ZIP to https://colab.research.google.com, a free notebook with a Google account. Type `!unzip` and its name, then `%cd` and the folder. Put `!` before each command. In part 1, write your orders into a file `by_hand.md` and type `!python3 night.py play 1 by_hand.md`. Download your files before you close the page.

## The commands

| After `python3 night.py` | What it does |
|---|---|
| `hand 1` | you are Tariq in night 1 |
| `play 1 old_page.md` | the program follows that page. Without a name, it takes `my_page.md` |
| `play all` | plays every night you have |
| `check` | names lines of `my_page.md` that Tariq cannot follow |
| `open 4` | keeps a copy of your page, and unpacks part 4 or 5 |
| `hint 1` | the next hint of a part |
| `logbook 1` | your part 1, for the app |

`python3 release.py 42` sends a version through the pipeline.
