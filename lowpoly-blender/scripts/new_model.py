"""Start a new low-poly model in a project folder. Run with ordinary Python, not inside Blender.

    python new_model.py prop|vehicle|character <project folder> <ModelName>

Writes <ModelName>.py and a copy of lowpoly_kit.py beside it, so the project no longer depends on this skill."""
import filecmp, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATES = {"prop": "template_prop.py", "vehicle": "template_vehicle.py", "character": "template_character.py"}


def main(args):
    if len(args) != 3 or args[0] not in TEMPLATES: sys.exit(__doc__)
    kind, folder, name = args
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,39}", name): sys.exit("ModelName: letters, digits and _ only, starting with a letter.")
    folder = pathlib.Path(folder).expanduser().resolve(); model, kit = folder / f"{name}.py", folder / "lowpoly_kit.py"
    if model.exists(): sys.exit(f"{model} already exists. Edit it, or choose another name.")
    folder.mkdir(parents=True, exist_ok=True)
    text, n = re.subn(r'"(Prop|Vehicle|Character)Template"', f'"{name}"', (HERE / TEMPLATES[kind]).read_text(encoding="utf8"))
    if not n: sys.exit("Template has no name to replace.")
    model.write_text(text, encoding="utf8")
    if not kit.exists(): shutil.copyfile(HERE / "lowpoly_kit.py", kit)
    elif not filecmp.cmp(kit, HERE / "lowpoly_kit.py", shallow=False):
        print("Note: the project already has a different lowpoly_kit.py. It was kept, because older models may rely on it.")
    print(f'Created {model}\nRun inside Blender:\nimport runpy; runpy.run_path(r"{model}")')


if __name__ == "__main__": main(sys.argv[1:])
