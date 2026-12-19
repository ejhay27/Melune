"""Initialize private local development state, preserving existing state."""
import os
from pathlib import Path


def data_dir():
    return Path(os.environ.get(
        "MELUNE_DEV_DATA_DIR", Path(__file__).resolve().parent / ".dev-data"
    )).resolve()


def initialize():
    from django.core.management.utils import get_random_secret_key

    directory = data_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = directory / "django-secret"
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return
    with os.fdopen(fd, "w", encoding="utf-8") as file:
        file.write(get_random_secret_key())


if __name__ == "__main__":
    initialize()
