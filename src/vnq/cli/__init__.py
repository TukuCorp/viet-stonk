"""Console entry point, `vnq <command>`. Each part holds its commands and adds them to the parser."""

import argparse

from vnq.cli import _data, _live, _paper, _research


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vnq", description="vnq point-in-time VN quant system")
    sub = parser.add_subparsers(dest="command", required=True)
    for part in (_data, _research, _paper, _live):  # the order of the help text
        part.register(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))
