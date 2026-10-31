"""A bounded British-to-US wording lint, not a general dictionary spell checker."""

import re
import subprocess
from pathlib import PurePosixPath

from .config import Config

# Explicit pairs avoid guessing at suffixes or changing valid US words.
WORDS = dict(pair.split(":") for pair in (
    "colour:color colours:colors coloured:colored colouring:coloring colourful:colorful "  # spelling-ok
    "favour:favor "  # spelling-ok
    "favours:favors favoured:favored favouring:favoring favourite:favorite favourites:favorites "  # spelling-ok
    "behaviour:behavior behaviours:behaviors behavioural:behavioral "  # spelling-ok
    "honour:honor honours:honors honoured:honored honouring:honoring "  # spelling-ok
    "labour:labor neighbour:neighbor neighbours:neighbors neighbourhood:neighborhood "  # spelling-ok
    "centre:center centres:centers centred:centered centring:centering "  # spelling-ok
    "theatre:theater theatres:theaters metre:meter metres:meters litre:liter litres:liters "  # spelling-ok
    "analyse:analyze analysed:analyzed analysing:analyzing "  # spelling-ok
    "organise:organize organises:organizes organised:organized organising:organizing "  # spelling-ok
    "organisation:organization organisations:organizations "  # spelling-ok
    "recognise:recognize recognises:recognizes recognised:recognized recognising:recognizing "  # spelling-ok
    "optimise:optimize optimises:optimizes optimised:optimized optimising:optimizing "  # spelling-ok
    "initialise:initialize initialises:initializes initialised:initialized initialising:initializing "  # spelling-ok
    "serialise:serialize serialises:serializes serialised:serialized serialising:serializing "  # spelling-ok
    "normalise:normalize normalises:normalizes normalised:normalized normalising:normalizing "  # spelling-ok
    "customise:customize customises:customizes customised:customized customising:customizing "  # spelling-ok
    "authorise:authorize authorises:authorizes authorised:authorized authorising:authorizing "  # spelling-ok
    "licence:license licences:licenses defence:defense offence:offense "  # spelling-ok
    "cancelled:canceled cancelling:canceling travelled:traveled travelling:traveling "  # spelling-ok
    "catalogue:catalog catalogues:catalogs "  # spelling-ok
).split())
PATTERN = re.compile(r"(?<![a-z])(?:" + "|".join(WORDS) + r")(?![a-z])", re.IGNORECASE)
EXEMPT = (PurePosixPath("docs/records"), PurePosixPath("backlog"))


def matches(text: str):
    for match in PATTERN.finditer(text):
        word = match.group()
        yield word, WORDS[word.lower()]


def main(cfg: Config) -> int:
    if cfg.get("project", "spelling") != "en-US":
        print("spelling: disabled (set [project] spelling = 'en-US')")
        return 0
    dirs = [PurePosixPath(d) for d in cfg.get("spelling", "scan_dirs")]
    files = subprocess.run(
        ["git", "ls-files", "-z", "-co", "--exclude-standard"],
        cwd=cfg.root, capture_output=True, text=True, check=True,
    ).stdout
    hits = 0
    for rel in sorted(set(files.split("\0")) - {""}):
        name = PurePosixPath(rel)
        if any(name.is_relative_to(d) for d in EXEMPT) or not any(name.is_relative_to(d) for d in dirs):
            continue
        path = cfg.root / rel
        if path.is_symlink() or not path.is_file():
            continue
        for word, replacement in matches(name.name):
            print(f"{rel}:0: {word} -> {replacement} (file name)")
            hits += 1
        try:
            body = path.read_text(encoding="utf-8")
        except (UnicodeError, OSError):
            continue
        if "\0" in body:
            continue
        for n, line in enumerate(body.splitlines(), 1):
            if "spelling-ok" in line:
                continue
            for word, replacement in matches(line):
                print(f"{rel}:{n}: {word} -> {replacement}")
                hits += 1
    print(f"spelling: {hits} US wording issue(s)" if hits else "spelling: clean")
    return int(hits > 0)
