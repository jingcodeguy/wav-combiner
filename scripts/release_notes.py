"""Render draft release notes from commits between version tags."""

import argparse
import os
import re
import subprocess


VERSION_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
CONVENTIONAL_SUBJECT = re.compile(r"([a-z]+)(?:\([^)]+\))?(!)?: (.+)")
SECTIONS = ("Breaking Changes", "What's New", "Fixes", "Documentation", "Other Changes")
SECTION_BY_TYPE = {"feat": "What's New", "fix": "Fixes", "docs": "Documentation"}
INTERNAL_TYPES = {"build", "chore", "ci", "refactor", "test"}


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8")


def version_tuple(tag):
    return tuple(map(int, tag[1:].split(".")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ref", help="Release tag, or HEAD to preview pending changes")
    ref = parser.parse_args().ref
    if ref != "HEAD" and not VERSION_TAG.fullmatch(ref):
        parser.error("expected a vX.Y.Z tag or HEAD")

    target = "HEAD" if ref == "HEAD" else f"refs/tags/{ref}"
    tags = git("tag", "--merged", target).splitlines()
    versions = [tag for tag in tags if VERSION_TAG.fullmatch(tag)]
    if ref != "HEAD":
        versions = [tag for tag in versions if version_tuple(tag) < version_tuple(ref)]
    previous = max(versions, key=version_tuple, default=None)
    history = f"refs/tags/{previous}..{target}" if previous else target

    sections = {name: [] for name in SECTIONS}
    fields = git("log", "--no-merges", "-z", "--format=%s%x00%b", history).split("\0")[:-1]
    for subject, body in zip(fields[::2], fields[1::2], strict=True):
        match = CONVENTIONAL_SUBJECT.fullmatch(subject)
        section, description = "Other Changes", subject
        if match:
            kind, breaking, description = match.groups()
            if breaking or re.search(r"^BREAKING[ -]CHANGE: ", body, re.MULTILINE):
                section = "Breaking Changes"
            elif kind in INTERNAL_TYPES:
                continue
            else:
                section = SECTION_BY_TYPE.get(kind, "Other Changes")
        sections[section].append(description)

    for section, entries in sections.items():
        if entries:
            print(f"## {section}\n")
            for entry in entries:
                print(f"- {entry}")
            print()

    if not any(sections.values()):
        print("No user-facing changes listed.\n")

    repository = os.environ.get("GITHUB_REPOSITORY")
    if previous and repository:
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        print(f"**Full changelog:** [{previous}...{ref}]({server}/{repository}/compare/{previous}...{ref})")


if __name__ == "__main__":
    main()
