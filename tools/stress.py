#!/usr/bin/env python3
"""Test \\bigintcalcDiv of ../bigintcalc.dtx with many generated cases.

All files are written to build/stress.
"""

import argparse
import os
import pathlib
import subprocess
import sys

sys.dont_write_bytecode = True

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
BUILD = ROOT / "build" / "stress"


def pdftex(*args):
    """Run pdfTeX in BUILD, searching the sources in ROOT and TOOLS."""
    env = dict(os.environ,
               TEXINPUTS=".:../..:../../tools:",
               max_print_line="10000")
    subprocess.run(["pdftex", "-interaction=nonstopmode", *args],
                   cwd=BUILD, env=env, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--random", type=int, default=500, metavar="N")
    parser.add_argument("--show", type=int, default=10, metavar="N",
                        help="failures to print (default: %(default)s)")
    args = parser.parse_args()

    BUILD.mkdir(parents=True, exist_ok=True)
    for name in ("bigintcalc.sty", "stress.log"):
        (BUILD / name).unlink(missing_ok=True)
    pdftex("-ini", "bigintcalc.dtx")
    if not (BUILD / "bigintcalc.sty").exists():
        sys.exit("error: bigintcalc.sty was not generated")
    subprocess.run([sys.executable, "-B", str(TOOLS / "testdiv.py"),
                    "-o", "testdiv.tex", "--seed", str(args.seed),
                    "--random", str(args.random)], cwd=BUILD, check=True)
    pdftex("-fmt", "latex", "stress.tex")

    log = (BUILD / "stress.log").read_text(errors="replace").splitlines()
    cases = [line for line in log if line.startswith("CASE ")]
    fails = [line for line in log if line.startswith("FAIL ")]
    errors = sum(line.startswith("! ") for line in log)
    complete = "testdiv end" in log

    for line in fails[:args.show]:
        print(line[:200])
    print(f"cases run: {len(cases)}, failures: {len(fails)}, "
          f"TeX errors: {errors}")
    if not complete:
        print("run aborted" + (f" at {cases[-1]}" if cases else ""))
    if fails or errors or not complete:
        sys.exit(1)
    print("All cases passed")


if __name__ == "__main__":
    main()
