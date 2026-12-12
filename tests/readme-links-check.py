#!/usr/bin/env python3
"""Check that README.md's line-number links still point at the code they describe.

Every link of the form github.com/marbaji/maze/blob/main/<path>#L<a>[-L<b>] in README.md is read from the
tracked file, and the lines must hold each token CLAIMS lists for that link, in the order the links appear.
A line number that drifts after a code change moves the range off its token and fails the check.
The words a reader sees for each link must name the same lines the link opens.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"https://github\.com/marbaji/maze/blob/main/([^\s)#]+)#L(\d+)(?:-L(\d+))?")
LABELLED = re.compile(r"\[([^\]]*)\]\(https://github\.com/marbaji/maze/blob/main/[^\s)#]+#(L\d+(?:-L\d+)?)\)")

# (path, tokens the README's sentence claims those lines hold), in link order
CLAIMS = [
    ("src/byok.js", ["clean(key)"]),                                   # the page trims the key
    ("src/byok.js", ["doFetch(API", "'x-api-key': k"]),                 # sent only in the x-api-key header to the API
    ("src/game.html", ["sessionStorage.getItem", "sessionStorage.setItem", "sessionStorage.removeItem"]),  # kept in sessionStorage
    ("src/game.html", ["function forget()", "halt()", "drop()"]),  # Forget key removes it and stops calls in flight
    ("src/game.html", ["$('forgetkey').addEventListener"]),  # the button is wired to forget()
    ("src/game.html", ["<!doctype html><html><head><meta http-equiv=\"Content-Security-Policy\"", "connect-src https://api.anthropic.com"]),  # the CSP
]


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    links = LINK.findall(readme)
    failures = []
    labelled = LABELLED.findall(readme)
    if len(labelled) != len(links):
        failures.append(f"README.md has {len(links)} line links, {len(labelled)} of them written as [words](link)")
    for label, anchor in labelled:
        shown = re.findall(r"L\d+(?:-L\d+)?", label)
        if shown != [anchor]:
            failures.append(f"link words {label!r} name {shown or 'no lines'}, the link opens {anchor}")
    if len(links) != len(CLAIMS):
        failures.append(f"README.md has {len(links)} line links, CLAIMS lists {len(CLAIMS)}")
    for (path, a, b), (want_path, tokens) in zip(links, CLAIMS):
        a, b = int(a), int(b or a)
        if path != want_path:
            failures.append(f"link to {path}#L{a}-L{b}: expected a link to {want_path}")
            continue
        lines = (ROOT / path).read_text(encoding="utf-8").split("\n")
        if not (1 <= a <= b <= len(lines)):
            failures.append(f"{path}#L{a}-L{b}: out of range ({len(lines)} lines)")
            continue
        chunk = "\n".join(lines[a - 1:b])
        for tok in tokens:
            if tok not in chunk:
                failures.append(f"{path}#L{a}-L{b} does not contain {tok!r}")
    if failures:
        print("FAILED readme-links-check\n  " + "\n  ".join(failures))
        return 1
    print(f"OK readme-links-check ({len(links)} links)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
