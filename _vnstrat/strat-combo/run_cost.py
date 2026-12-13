import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify as V  # noqa: E402

name, cost = sys.argv[1], sys.argv[2]
_obj, params = V.CANDIDATES[name]
res = V.run_one(name, params, cost)
print(res, flush=True)
