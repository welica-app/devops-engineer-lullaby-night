"""Sends one version of the service through the jobs of a pipeline file.
python3 release.py 41                 uses pipeline.yml
python3 release.py 41 my_draft.yml    uses another file"""
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
KEYS = {"run", "needs", "ask", "wait", "allow_failure"}
RUNS = {"test", "pack", "start", "publish"}


def read(path):
    """Read the jobs. Stops with the number of the line that it does not understand."""
    jobs, job, listing = {}, None, False
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = re.sub(r"(^|\s)#.*$", "", raw).rstrip()
        if not line.strip() or line.strip() in ("jobs:", "---") or line.strip().startswith("```"):
            continue
        deep, text = len(line) - len(line.lstrip()), line.strip()
        if listing and text.startswith("- "):
            jobs[job]["needs"].append(text[2:].strip(" \"'"))
            continue
        listing = False
        m = re.match(r"([\w -]+):\s*(.*)$", text)
        if not m or not deep:
            sys.exit(f"{path}, line {n}: I cannot read this: {text}")
        key, value = m[1].strip(), m[2].strip(" \"'")
        if not value and key != "needs":
            job = key
            jobs[job] = {"needs": [], "wait": 0, "ask": "song", "allow_failure": False}
        elif job is None or key not in KEYS:
            sys.exit(f"{path}, line {n}: I do not know '{key}'. The keys are: {', '.join(sorted(KEYS))}")
        elif key == "needs":
            jobs[job]["needs"] = [x.strip(" \"'") for x in value.strip("[]").split(",") if x.strip()]
            listing = not value
        elif key == "wait":
            if not re.match(r"\d+", value):
                sys.exit(f"{path}, line {n}: wait takes a number of seconds")
            jobs[job]["wait"] = int(re.match(r"\d+", value)[0])
        elif key == "allow_failure":
            jobs[job][key] = value.lower() in ("true", "yes")
        else:
            jobs[job][key] = value
    for name, j in jobs.items():
        if j.get("run") not in RUNS:
            sys.exit(f"{path}: the job '{name}' needs a line 'run:' with one of: {', '.join(sorted(RUNS))}")
        if j["ask"] not in ("song", "front page"):
            sys.exit(f"{path}: the job '{name}' can ask for: song, front page")
        for x in j["needs"]:
            if x not in jobs:
                sys.exit(f"{path}: the job '{name}' needs '{x}', and there is no such job")
    return jobs


def test(source, version, job):
    r = subprocess.run([sys.executable, "test_app.py"], cwd=source, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout.strip().splitlines() or ["no result"])[-1] + ", in the source folder"


def pack(source, version, job):
    OUT.mkdir(exist_ok=True)
    names = [x for x in (source / "pack_list.txt").read_text(encoding="utf-8").split() if x]
    with zipfile.ZipFile(OUT / f"app-{version}.zip", "w") as z:
        for x in names:
            for f in sorted((source / x).rglob("*")) if (source / x).is_dir() else [source / x]:
                z.write(f, f.relative_to(source))
        count = len(z.namelist())
    return True, f"out/app-{version}.zip, {count} files"


def start(source, version, job):
    box = OUT / f"app-{version}.zip"
    if not box.exists():
        return False, "there is no packed app to start"
    folder = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(box) as z:
        z.extractall(folder)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    app = subprocess.Popen([sys.executable, "app.py", str(port)], cwd=folder)
    begin, path = time.time(), "/song?family=17" if job["ask"] == "song" else "/"
    try:
        while True:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
                    r.read()
                return True, f"asked for: {job['ask']}. It came after {time.time() - begin:.0f} seconds"
            except urllib.error.HTTPError as e:
                return False, f"asked for: {job['ask']}. The app says: {e.read().decode('utf-8')}"
            except OSError:
                if time.time() - begin >= job["wait"]:
                    return False, f"asked for: {job['ask']}. No answer after {job['wait']} seconds"
                time.sleep(0.3)
    finally:
        app.kill()
        app.wait()
        shutil.rmtree(folder, ignore_errors=True)


def publish(source, version, job):
    return True, f"version {version} is on its way to 3,000 families"


def main(version, path):
    jobs, state, out = read(path), {}, False
    with zipfile.ZipFile(HERE / "versions.zip") as z, tempfile.TemporaryDirectory() as folder:
        names = [n for n in z.namelist() if n.startswith(version + "/")]
        if not names:
            sys.exit("Type one of the versions: 40, 41 or 42")
        for n in names:
            z.extract(n, folder)
        source = Path(folder) / version
        (OUT / f"app-{version}.zip").unlink(missing_ok=True)
        print(f"Version {version}, with {Path(path).name}")
        while len(state) < len(jobs):
            ready = [n for n, j in jobs.items() if n not in state and all(x in state for x in j["needs"])]
            if not ready:
                sys.exit("Some jobs wait for each other, so none of them can start.")
            name = ready[0]
            job = jobs[name]
            held = [x for x in job["needs"] if state[x] == "stop"]
            if held:
                state[name] = "stop"
                print(f"  {name:<14} did not run             it needs: {', '.join(held)}")
                continue
            good, said = {"test": test, "pack": pack, "start": start, "publish": publish}[job["run"]](source, version, job)
            state[name] = "go" if good or job["allow_failure"] else "stop"
            out = out or (job["run"] == "publish" and good)
            word = "passed" if good else "failed, and it may" if job["allow_failure"] else "FAILED"
            print(f"  {name:<14} {word:<23} {said}")
    colour = "GREEN" if "stop" not in state.values() else "RED"
    print(f"{colour}. Version {version} {'goes out' if out else 'does not go out'}.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    file = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "pipeline.yml"
    if not file.exists():
        sys.exit(f"I cannot find {file}.")
    main(sys.argv[1].lstrip("v"), file)
