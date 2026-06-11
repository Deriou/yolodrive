from pathlib import Path
import sys


MODULE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE_ROOT / "src"))
sys.path.insert(0, str(MODULE_ROOT))

from vehicle_tracking.cli import main  # noqa: E402


if __name__ == "__main__":
    main()
