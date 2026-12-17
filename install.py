"""Install the lowpoly-blender skill for Claude, Codex and Antigravity.

    python install.py                      all apps found on this computer
    python install.py claude codex         only these
    python install.py --project <folder>   only for one project (all three apps)
    python install.py --remove             take it out again

Run it again after changing the skill, to update the installed copies."""
import pathlib, re, shutil, sys

NAME = "lowpoly-blender"; SRC = pathlib.Path(__file__).resolve().parent / NAME; HOME = pathlib.Path.home()
# app -> (folder that shows the app is used, folder it reads skills from)
APPS = {"claude": (HOME / ".claude", HOME / ".claude/skills"),
        "codex": (HOME / ".codex", HOME / ".agents/skills"),
        "antigravity": (HOME / ".gemini", HOME / ".gemini/config/skills")}


def ours(folder):
    f = folder / "SKILL.md"
    return f.is_file() and re.search(rf"^name: {NAME}\s*$", f.read_text(encoding="utf8"), re.M)


def put(app, where, remove):
    dst = where / NAME
    if dst.is_symlink() or (dst.exists() and not ours(dst)): print(f"  {app}: skipped, {dst} is something else"); return False
    if dst.exists(): shutil.rmtree(dst)
    elif remove: print(f"  {app}: was not installed"); return True
    if not remove: shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__", "evals"))
    print(f"  {app}: {'removed from' if remove else 'installed in'} {dst}"); return True


def main(args):
    remove = "--remove" in args; args = [a for a in args if a != "--remove"]
    if not ours(SRC): sys.exit(f"The skill folder is missing: {SRC}")
    if args[:1] == ["--project"]:
        if len(args) != 2: sys.exit(__doc__)
        root = pathlib.Path(args[1]).expanduser().resolve()
        if not root.is_dir(): sys.exit(f"No such folder: {root}")
        todo = [("claude", root / ".claude/skills"), ("codex and antigravity", root / ".agents/skills")]
    else:
        if set(args) - set(APPS): sys.exit(__doc__)
        todo = [(a, APPS[a][1]) for a in (args or [a for a in APPS if APPS[a][0].is_dir()])]
        if not todo: sys.exit("None of the three apps was found. Name one, for example: python install.py codex")
    ok = all([put(a, w, remove) for a, w in todo])
    print("Restart the apps, or start a new chat, to load the change."); sys.exit(0 if ok else 1)


if __name__ == "__main__": main(sys.argv[1:])
