"""Read a map file and split its lines into hubs and connections."""

from pathlib import Path


class Tools():
    """Read a map file and split it into hubs and connections."""

    @staticmethod
    def get_data(path: Path) -> list[dict[str, str]]:
        """Read a map file and keep every non-comment line.

        Args:
            path (Path): Path of the map file.

        Returns:
            list[dict[str, str]]: One dictionary per line. The key is the
                line type and the value is the rest of the line.

        Raises:
            Exception: If the file is empty.
            ValueError: If a line has an unknown key, bad syntax, or no value.
        """
        try:
            with open(path, 'r') as f:
                file = f.readlines()
        except FileNotFoundError as e:
            print(e)
        except PermissionError as e:
            print(e)
        except Exception as e:
            print(e)

        if not file:
            raise Exception("Error: Empty file")

        valid_key: list[str] = ["nb_drones", "start_hub",
                                "end_hub", "hub", "connection"]
        raw: list[dict[str, str]] = []
        index = 0
        for i in range(len(file)):
            line_number = i + 1
            store: dict[str, str] = {}
            if file[i].startswith('#') or not file[i].strip():
                continue
            else:
                if '#' in file[i]:
                    index = file[i].index('#')
                    value = file[i][:index]
                else:
                    value = file[i]
                temp: list[str] = value.strip().split(':')
                if len(temp) != 2:
                    raise ValueError("Error: Invalid syntax "
                                     f"in line {line_number}.\n")
                store['line'] = str(line_number)
                store[temp[0].strip()] = temp[1].strip()
                if temp[0].strip() not in valid_key:
                    raise ValueError("Error: Unknown map key "
                                     f"in line {line_number}.\n")
                if not store[temp[0].strip()]:
                    raise ValueError("Error: Missing value in line "
                                     f"{line_number}")
                raw.append(store)

        return raw

    @staticmethod
    def get_hub_data(raw: list[dict[str, str]]) -> list[dict[str, str]]:
        """Collect the hub, start, and end lines.

        Args:
            raw (list[dict[str, str]]): Lines returned by get_data.

        Returns:
            list[dict[str, str]]: Hub lines, including the start and the end.

        Raises:
            ValueError: If a hub value is missing, or if the file does not
                contain exactly one start and one end.
        """
        check_start: list[str] = []
        check_end: list[str] = []
        hubs: list[dict[str, str]] = []

        for line in raw:
            if "hub" in line.keys():
                hubs.append(line)
                if not line.values():
                    raise ValueError("Error: Hub declared with missing value "
                                     f"in line '{line}'.\n")
            if "start_hub" in line.keys():
                check_start.append('start_hub')
                hubs.append(line)
            if "end_hub" in line.keys():
                check_end.append('end_hub')
                hubs.append(line)

        if len(check_start) != 1:
            raise ValueError("Error: There must be exactly one start_hub.")
        if len(check_end) != 1:
            raise ValueError("Error: There must be exactly one end_hub.")

        return hubs

    @staticmethod
    def get_connection_data(raw: list[dict[str, str]]) -> list[dict[str, str]]:
        """Collect the connection lines.

        Args:
            raw (list[dict[str, str]]): Lines returned by get_data.

        Returns:
            list[dict[str, str]]: Connection lines.

        Raises:
            ValueError: If a connection line has no value.
        """
        links: list[dict[str, str]] = []
        for line in raw:
            if "connection" in line.keys():
                links.append(line)
                if not line.values():
                    raise ValueError(
                        "Error: Connection declared with missing "
                        f"value in line {enumerate(raw, start=1)}.\n")

        return links
