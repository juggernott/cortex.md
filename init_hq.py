"""Create a new, local Cortex workspace from the bundled Markdown examples."""

import argparse
from pathlib import Path
from shutil import copytree


def create(destination):
    starter = Path(__file__).resolve().with_name("starter")
    destination = Path(destination).resolve()
    if destination.is_relative_to(starter.parent):
        raise ValueError("Choose a new folder outside the toolkit repository.")
    copytree(starter, destination)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    try:
        print(create(parser.parse_args().destination))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not create workspace. {error}\n")
