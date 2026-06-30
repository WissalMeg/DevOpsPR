import py_compile
import sys
from pathlib import Path


failed = False
for path in [*Path("app").rglob("*.py"), *Path("tests").rglob("*.py")]:
    try:
        py_compile.compile(str(path), doraise=True)
    except py_compile.PyCompileError as exc:
        failed = True
        print(exc.msg, file=sys.stderr)

sys.exit(1 if failed else 0)

