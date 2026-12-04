import importlib.util
import pathlib
import sys

APP = pathlib.Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(APP / "processing"))


def load_handler(folder: str):
    """Both Lambdas are called handler.py, so load each one by its file path."""
    spec = importlib.util.spec_from_file_location(f"{folder}_handler", APP / folder / "handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
