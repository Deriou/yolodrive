from __future__ import annotations

import importlib
import platform
import sys


REQUIRED_MODULES = (
    ("cv2", "OpenCV"),
    ("easydict", "EasyDict"),
    ("haversine", "haversine"),
    ("matplotlib", "Matplotlib"),
    ("numpy", "NumPy"),
    ("pandas", "pandas"),
    ("scipy", "SciPy"),
    ("seaborn", "seaborn"),
    ("torch", "PyTorch"),
    ("torchvision", "torchvision"),
    ("yaml", "PyYAML"),
)


def module_version(module: object) -> str:
    return str(getattr(module, "__version__", "installed"))


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"System: {platform.system()} {platform.release()}")

    failed = False
    loaded: dict[str, object] = {}

    for module_name, display_name in REQUIRED_MODULES:
        try:
            module = importlib.import_module(module_name)
            loaded[module_name] = module
            print(f"[OK] {display_name}: {module_version(module)}")
        except Exception as exc:
            failed = True
            print(f"[FAIL] {display_name}: {exc}")

    torch = loaded.get("torch")
    if torch is not None:
        cuda_available = bool(torch.cuda.is_available())
        print(f"CUDA available: {cuda_available}")
        print(f"PyTorch CUDA runtime: {torch.version.cuda}")
        if cuda_available:
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            memory_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"GPU memory: {memory_gb:.1f} GB")
        else:
            print("GPU acceleration is unavailable; CPU inference will be slow.")

    if failed:
        print("\nEnvironment verification failed.")
        return 1

    print("\nEnvironment verification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
