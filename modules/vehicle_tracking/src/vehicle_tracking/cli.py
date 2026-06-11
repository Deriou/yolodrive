import argparse

from .paths import MODULE_ROOT
from .pipeline import run_tracking


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run YOLOv5 + DeepSORT vehicle tracking."
    )
    parser.add_argument(
        "--config",
        default=str(MODULE_ROOT / "configs" / "inference.yaml"),
        help="Inference YAML configuration file.",
    )
    args = parser.parse_args()
    run_tracking(args.config)


if __name__ == "__main__":
    main()
