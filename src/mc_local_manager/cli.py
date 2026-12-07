"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import Config, check, command, initialize, load_config, run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Unofficial local Minecraft Java server launcher")
    commands = parser.add_subparsers(dest="action", required=True)
    init = commands.add_parser("init", help="create a local server configuration")
    init.add_argument("directory", type=Path)
    init.add_argument("--jar", default="server.jar", help="server jar filename or path")
    init.add_argument("--min-mb", type=int, default=1024, help="initial Java heap, MB")
    init.add_argument("--max-mb", type=int, default=2048, help="maximum Java heap, MB")
    init.add_argument("--java", default="java", help="Java command or executable path")
    for name in ("check", "plan", "run"):
        sub = commands.add_parser(name)
        sub.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    directory = args.directory.resolve()

    try:
        if args.action == "init":
            config = Config(args.jar, args.min_mb, args.max_mb, args.java)
            created = initialize(directory, config)
            print(f"Created {created}")
            print("Download a server jar separately, then read the Minecraft EULA before setting eula=true.")
            return 0
        config = load_config(directory)
        if args.action == "plan":
            print("Working directory:", directory)
            print("Command:", " ".join(command(directory, config)))
            return 0
        problems = check(directory, config)
        if args.action == "check":
            if problems:
                for problem in problems:
                    print(f"Problem: {problem}")
                return 1
            print("Ready to start. This does not guarantee server performance.")
            return 0
        if problems:
            for problem in problems:
                print(f"Problem: {problem}", file=sys.stderr)
            return 1
        print("Starting server. Type 'stop' in the server console for a clean shutdown.")
        return run(directory, config)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
