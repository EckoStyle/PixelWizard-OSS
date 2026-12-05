"""Safe, collision-resistant output filenames."""
from pathlib import Path

def reserve_output(directory: Path, stem: str, scale: int) -> Path:
    directory = Path(directory)
    index = 0
    while True:
        suffix = f"_{index}" if index else ""
        target = directory / f"{stem}_x{scale}{suffix}.png"
        try:
            with target.open("xb"):
                pass
            return target
        except FileExistsError:
            index += 1
