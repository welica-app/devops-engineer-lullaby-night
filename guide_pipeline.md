# The pipeline file

A pipeline is a list of jobs that a new version goes through by itself. Ours stands in `pipeline.yml`.

Here is one from another team. They make a menu for a restaurant.

    jobs:
      spelling:
        run: test
        allow_failure: true
      print:
        run: publish
        needs: [spelling]

`print` waits for `spelling`. But `spelling` is allowed to fail. If it finds a mistake, it says so, and the menu is printed all the same.

## The keys

| Key | What it says |
|---|---|
| `run` | What the job does. `test` runs the tests. `pack` puts the files on the pack list into one ZIP file, the packed app. `start` starts the packed app and asks it for something. `publish` sends the version to the families |
| `needs` | The jobs that must be good before this one begins. If one of them stops, this job does not run |
| `allow_failure` | With `true`, a failure is written down and nothing stops |
| `ask` | Only for `start`. What to ask the app for: `song` or `front page` |
| `wait` | Only for `start`. How many seconds the app may take before it answers. With 0, it is asked once, straight away |

`python3 release.py 41` sends version 41 through `pipeline.yml`. With a second name, such as `python3 release.py 41 my_draft.yml`, it uses that file.

# A draft for the change

**With an AI assistant.** Use https://gemini.google.com from the age of 16, or https://chatgpt.com. If you are under 18, ask a parent or guardian before you use ChatGPT. Never paste real names, contact details, passwords or anything private. The files here are made up, so you may paste them.

Send this, with the text of `pipeline.yml` and the table of keys pasted under it:

    Change this pipeline file.
    A version whose packed app cannot play a song must not go out.
    A version whose packed app can play a song must go out.
    Use only the keys in the table. Change as little as you can.
    Give me the whole file, and explain each line that you changed.

Save the file that you get as `my_draft.yml`, beside `pipeline.yml`.

**Without an assistant.** Use `draft.yml`. It is made up, in the style of what an assistant sends back. Wherever the project says `my_draft.yml`, type `draft.yml`.
