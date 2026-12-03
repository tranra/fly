"""Method to choose map."""

from pathlib import Path
import sys
import argparse


def map_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Fly-in',
                                     usage='uv run python -m src'
                                     '[MAP=<path>]')
    parser.add_argument('MAP=', type=str)
    return parser.parse_args()


def map_choice() -> Path:
    print("\nFly_in")
    print("-"*30)

    arg = map_parser()
    if not arg.MAP:
        raise argparse.ArgumentTypeError(
            'Error: Missing path.')

    root = Path.cwd()
    if arg.endswith(".txt"):
        map = next(root.rglob(arg.MAP))
        if not map:
            raise argparse.ArgumentTypeError(
                'Error: Path cannot be empty.')
    else:
        target: Path = root/Path(arg.MAP)
        while not target.is_file():
            if target.is_dir():
                contents: list[str] = sorted(
                    [item.name for item in target.iterdir()])
            if not contents:
                raise Exception("Error: No available map.")
            print("\nAvailable map:\n")
            for i in range(len(contents)):
                print(f"{i + 1}- {contents[i]}")
            choice = input("\nChoose map: ")
            try:
                level = int(choice)
                if 1 > level <= len(contents):
                    raise Exception("Eroor: Invalid choice!")
                subdir = root/contents[int(level) - 1]
                # print(f"Subdirectory: {subdir}")
                target = target/subdir
                if target.is_file() and target.name.endswith('.txt'):
                    map = target
                elif target.is_file() and not target.name.endswith('.txt'):
                    raise Exception("Error: Map file should be a text file.")
            except ValueError:
                print("Eroor: Invalid choice!")
                sys.exit(1)
            except Exception as e:
                print(e)
                sys.exit(1)

    return map


def choose_map() -> Path:
    """Ask for a map category and a file, then return that file.

    Returns:
        Path: Path of the chosen map file.

    Raises:
        Exception: If the maps directory or the chosen category is empty,
            or if the typed choice is out of range.
    """
    print("\nFly_in")
    print("-"*30)

    project_root = Path.cwd()
    map_dir = project_root/"maps"
    categories: list[str] = sorted([item.name for item in map_dir.iterdir()
                                    if item.is_dir()])
    if not categories:
        raise Exception("Error: No available map.")

    print("\nAvailable map level:\n")
    for i in range(len(categories)):
        print(f"{i + 1}- {categories[i]}")
    level_choice = input("\nChoose level: ")

    try:
        level = int(level_choice)
        if 1 > level <= len(categories):
            raise Exception("Eroor: Invalid choice!")
        subdir = map_dir/categories[int(level) - 1]
        # print(f"Subdirectory: {subdir}")
    except ValueError:
        print("Eroor: Invalid choice!")
        sys.exit(1)
    except Exception as e:
        print(e)
        sys.exit(1)

    print('\n')
    files: list[str] = sorted(
        [item.name for item in subdir.iterdir() if item.is_file()])
    if not files:
        raise Exception("Error: No available map.")

    for i in range(len(files)):
        print(f"{i + 1}- {files[i]}")
    map_choice = input("\nChoose map: ")

    try:
        map_file = int(map_choice)
        if 1 > map_file <= len(files):
            raise Exception('Eroor: Invalid choice!')
        chosen = subdir/files[int(map_file) - 1]
    except ValueError:
        print("Eroor: Invalid choice!")
        sys.exit(1)
    except Exception as e:
        print(e)
        sys.exit(1)

    return chosen
