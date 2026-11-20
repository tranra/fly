from pathlib import Path
import sys


def choose_map() -> Path:
    """
    Choose map form map directory via input choices.

    Return:
        Path: path tp the chosen map.
    """

    # project_root = Path(__file__).resolve().parents[1]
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
        print(f"Subdirectory: {subdir}")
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
