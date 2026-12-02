"""CLI: python -m emojifics <command>"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    parser = argparse.ArgumentParser(
        prog="python -m emojifics",
        description=(
            "Context to picture vars. Recipes in git. "
            "install builds a local pack; binaries are never committed."
        ),
    )
    sub = parser.add_subparsers(dest="command")

    inst = sub.add_parser(
        "install",
        help="Build the local pack (default: gitignored assets/set/)",
    )
    inst.add_argument(
        "--pack-dir",
        default=None,
        help="Override pack directory (default: <repo>/assets/set, or EMOJIFICS_PACK)",
    )

    comp = sub.add_parser(
        "compose",
        help="Compose a word from tags (classifier last, variable length)",
    )
    comp.add_argument(
        "--text",
        default=None,
        help="Cover a phrase, post, or article. Length follows the source. Overrides positional tags.",
    )
    comp.add_argument("concepts", nargs="*", help="Concept tags in order")
    comp.add_argument(
        "--classifier",
        default=None,
        help="Optional classifier key (e.g. movies). Appended last.",
    )
    comp.add_argument(
        "--script",
        default="emoji",
        choices=["emoji", "hiero", "both"],
        help="Picture script (default emoji; hiero is parked)",
    )

    look = sub.add_parser("lookup", help="Look up one or more sign keys")
    look.add_argument("concepts", nargs="+")
    look.add_argument(
        "--script",
        default="emoji",
        choices=["emoji", "hiero", "both"],
    )

    found = sub.add_parser(
        "find",
        help="Search keys, aliases, classifiers, cues, notes, and emoji",
    )
    found.add_argument(
        "query",
        help="English or an emoji. Prints kind, name, key, and picture.",
    )

    prev = sub.add_parser(
        "preview",
        help="Live examples gallery (compose from recipes, not README tables)",
    )
    prev.add_argument("--port", type=int, default=8767)

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "install":
        from emojifics.install import install

        path = install(pack_dir=args.pack_dir)
        print(f"Pack ready: {path}")
        print("Unicode chrome + signs.json. Nothing was downloaded.")
        return 0
    if args.command == "compose":
        from emojifics.compose import compose, compose_text, print_examples

        if args.text:
            print(
                compose_text(
                    args.text,
                    classifier=args.classifier,
                    script=args.script,
                )
            )
            return 0
        if not args.concepts:
            print_examples()
            return 0
        print(
            compose(
                args.concepts,
                classifier=args.classifier,
                script=args.script,
            )
        )
        return 0
    if args.command == "lookup":
        from emojifics.compose import lookup

        for concept in args.concepts:
            pic = lookup(concept, script=args.script)
            print(f"{concept}: {pic if pic else '(none)'}")
        return 0
    if args.command == "find":
        from emojifics.compose import find

        rows = find(args.query)
        if not rows:
            print("(none)")
            return 0
        for hit in rows:
            print(f"{hit.kind}\t{hit.name}\t{hit.key}\t{hit.emoji}")
        return 0
    if args.command == "preview":
        from pathlib import Path

        tools = Path(__file__).resolve().parent.parent / "tools"
        if not (tools / "preview.py").is_file():
            raise SystemExit(
                "preview needs the git clone (tools/preview.py). "
                "pip install -e . from the clone, then retry."
            )
        sys.path.insert(0, str(tools))
        import preview as preview_gallery

        preview_gallery.serve(port=args.port)
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
