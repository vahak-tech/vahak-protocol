"""Build the vahak-protocol wheel and verify its minimal runtime dependencies."""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECK = """
import importlib.util
extra = [n for n in ("httpx", "fastapi", "vahan", "vahak") if importlib.util.find_spec(n)]
assert not extra, f"the protocol package pulled in {extra}"
import vahak_protocol.jobs, vahak_protocol.events, vahak_protocol.pairing
"""


def run(*argv, **kwargs):
    done = subprocess.run(argv, capture_output=True, text=True, **kwargs)
    if done.returncode:
        sys.exit(f"failed: {' '.join(map(str, argv))}\n{done.stdout}\n{done.stderr}")
    return done.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", default=f"{sys.version_info[0]}.{sys.version_info[1]}")
    args = parser.parse_args()
    work = Path(tempfile.mkdtemp(prefix="vahak-protocol-wheel-"))
    try:
        wheels = work / "wheels"
        run("uv", "build", "--wheel", "--out-dir", wheels, cwd=ROOT)
        env = work / "env"
        run("uv", "venv", "--seed", "--python", args.python, env)
        python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        wheel = next(wheels.glob("vahak_protocol-*.whl"))
        run(python, "-m", "pip", "install", "--quiet", str(wheel), cwd=work)
        run(python, "-I", "-c", CHECK, cwd=work)
        print(f"ok  vahak-protocol installs alone on Python {args.python}")
    finally:
        import shutil

        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
