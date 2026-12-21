import sys, pathlib
root = pathlib.Path(__file__).parent
for p in ("java-analyzer", "decision-engine"):
    sys.path.insert(0, str(root / p))
