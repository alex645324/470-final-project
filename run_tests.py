"""Compare each fixture against its saved output or error via the public CLI."""

import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def invoke(script, *arguments):
    return subprocess.run(
        [sys.executable, str(ROOT / script), *map(str, arguments)],
        capture_output=True,
        text=True,
        timeout=5,
    )


def result(process):
    return process.returncode, process.stdout, process.stderr


def main():
    fixtures = sorted((ROOT / "tests").glob("*.tiny"))
    passed = 0
    with tempfile.TemporaryDirectory() as directory:
        for source in fixtures:
            try:
                error_file = source.with_suffix(".err")
                output_file = source.with_suffix(".out")
                if error_file.exists() == output_file.exists():
                    raise ValueError("expected exactly one .out or .err file")

                if error_file.exists():
                    expected = (1, "", error_file.read_text(encoding="utf-8"))
                else:
                    expected = (0, output_file.read_text(encoding="utf-8"), "")
                actual = result(invoke("tiny.py", source))
                if actual != expected:
                    raise ValueError(f"expected {expected!r}, got {actual!r}")

                if output_file.exists():
                    bytecode = Path(directory) / (source.stem + ".tbc")
                    compile_result = result(invoke("tiny.py", source, "--emit", bytecode))
                    if compile_result != (0, "", ""):
                        raise ValueError(f"bytecode compilation failed: {compile_result!r}")
                    actual = result(invoke("vm.py", bytecode))
                    if actual != expected:
                        raise ValueError(f"standalone VM expected {expected!r}, got {actual!r}")

                print(f"PASS {source.name}")
                passed += 1
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                print(f"FAIL {source.name}: {error}")

    print(f"{passed}/{len(fixtures)} test programs passed.")
    return 0 if fixtures and passed == len(fixtures) else 1


if __name__ == "__main__":
    sys.exit(main())
