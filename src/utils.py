from pathlib import Path


class Tools():
    @staticmethod
    def get_data(path: Path) -> list[dict[str, str]]:
        """
        Open the map file, get all usefull content inside it.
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
        for i in range(len(file)):
            store: dict[str, str] = {}
            if file[i].startswith('#') or not file[i].strip():
                continue
            else:
                temp: list[str] = file[i].strip().split(':')
                if len(temp) != 2:
                    raise ValueError("Error: Invalid syntax "
                                     f"in line {enumerate(file, start=1)}.\n")
                store[temp[0].strip()] = temp[1].strip()
                if temp[0].strip() not in valid_key:
                    raise ValueError("Error: Unknown map key "
                                     f"in line {enumerate(file, start=1)}.\n")
                if not store[temp[0].strip()]:
                    raise ValueError("Error: Missing value in line "
                                     f"{enumerate(file, start=1)}")
                raw.append(store)

        return raw

    @staticmethod
    def get_hub_data(raw: list[dict[str, str]]) -> list[dict[str, str]]:
        """
        Get all hub configurations and put it in a list of strings.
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
        """
        Get all connections in the map and put it in a list of strings.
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
