import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(ROOT / "launcher"))
sys.path.insert(0, str(ROOT / "processing"))
