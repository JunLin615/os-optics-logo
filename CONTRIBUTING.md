# Contributing

This repository holds static brand assets and the script that generates them. Change the geometry, colours or
layout in [`scripts/build_assets.py`](scripts/build_assets.py), not in a generated file. `manifest.json` is
generated too.

Owner-authorized Developers can [decide architecture and technical versions](AGENTS.md#developer-authority)
and [manage issues within their assignment](AGENTS.md#github-issues) without further approval.
Release numbering and publication require separate authorization.

## Check an asset change

Choose useful checks for the change. Run them from the repository root in a POSIX shell (Git Bash on Windows).
If Windows provides only the Python launcher, replace `python` with `py -3` in each command.
Use an interpreter with Pillow installed for regeneration and pixel comparison.

**1. Regenerate** (needs `Pillow`): `python scripts/build_assets.py`

- The wordmark PNGs, banners and watermarks use Microsoft YaHei, Segoe UI and Consolas from `C:\Windows\Fonts`.
  Without those fonts the script stops with `OSError: cannot open resource`, after it has rewritten `mark/`, `icons/`
  and `lockups/svg/` but before the lockup PNGs, `social/`, `hardware/` and `manifest.json`. Discard that partial
  output with `git restore mark icons lockups`, and regenerate on Windows. Do not substitute other fonts.
- Another Pillow version can compress a PNG differently, so `git diff` lists files whose image did not change. This
  compares decoded pixels, including every size of the favicon. A missing or added size counts as a change. Commit only the files you meant to change.

```bash
python - <<'EOF'
import io, subprocess
from PIL import Image
git = lambda *a: subprocess.run(["git", *a], capture_output=True, check=True).stdout

def pixels(source):
    with Image.open(source) as image:
        if image.format == "ICO":
            return {size: image.ico.getimage(size).convert("RGBA").tobytes()
                    for size in image.ico.sizes()}
        return {image.size: image.convert("RGBA").tobytes()}

for p in git("diff", "--name-only", "--diff-filter=M", "HEAD", "--", "*.png", "*.ico").decode().splitlines():
    if pixels(io.BytesIO(git("show", f"HEAD:{p}"))) != pixels(p):
        print("changed:", p)
EOF
```

**2. Check the manifest and the files** (standard library only). This confirms that the manifest lists exactly the
files present, PNG sizes match, every SVG parses, and `mark/` and `hardware/` SVGs have no `transform`. The favicon
and lockup SVGs do use a `transform` to place the mark.

```bash
python - <<'EOF'
import json, struct
import xml.etree.ElementTree as ET
from pathlib import Path

m = json.loads(Path("manifest.json").read_text(encoding="utf-8"))
paths = [a["path"] for a in m["assets"]]
assert m["total_assets"] == len(paths) == len(set(paths))
dirs = ["mark", "icons", "lockups", "social", "hardware"]
files = {p.as_posix() for d in dirs for p in Path(d).rglob("*") if p.is_file()}
assert set(paths) == files, set(paths) ^ files
for a in m["assets"]:
    p = Path(a["path"])
    assert a["raw_url"] == f'{m["raw_base_url"]}/{a["path"]}', p
    if p.suffix == ".png":
        assert struct.unpack(">II", p.read_bytes()[16:24]) == (a["width"], a["height"]), p
    if p.suffix == ".svg":
        tree = ET.parse(p)
        if p.parts[0] in ("mark", "hardware"):
            assert not any("transform" in e.attrib for e in tree.iter()), p
print("OK:", len(paths), "assets")
EOF
```

**3. Look at the result.** View each changed image on a light and a dark background, and the favicon at 16 px. List
the changed assets and these results in the pull request. Other sites load these files from `main` by raw URL, so
treat a rename or a removal as a breaking change.

A documentation-only change needs none of these steps.

## CI policy and budget

The recurring CI budget is **zero runner minutes**. There is no workflow for pull requests, `main`, a schedule or
releases. Assets change rarely, the checks above take seconds, a full regeneration needs fonts a Linux runner does not
have, and whether the artwork is right is a visual decision. Do not wait for a hosted check here.

Add automation only for a real, repeated regression that the checks above would not have caught. The pull request that
adds it must state:

- what it catches, with the past failures;
- its trigger, expected frequency and runner minutes, and the manual step it replaces;
- who maintains it.

Keep it to one job under 2 minutes, limited to the paths it checks, with read-only permissions. It must not commit,
regenerate or publish assets from a pull request. If it goes over 2 minutes, record the reason and the measured cost
in the pull request. The 2 minutes are a target, not a reason to drop a check. Review it at each asset release from its
existing Actions records, and remove it if it has caught nothing or repeats a local check.
