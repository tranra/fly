import pygame


class Hub():
    def __init__(self, name: str, x: int, y: int, color: str,
                 zone: str, max_drone: int, is_visited: bool):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.zone = zone
        self.max_drone = max_drone
        self.is_visited = is_visited
        self.next_hub: list[str] = []
        self.cost: int | float = float('inf')

    @classmethod
    def host(cls, content: dict[str, str]) -> "Hub":
        """
        Hub configuration.
        """

        var = list(content.values())[0]
        index = var.find("[")
        basic: str = var[:index]
        data = var[index:]
        if not (data.startswith('[') and data.endswith(']')):
            raise ValueError(
                f"Error: Invalid value '{data}' in '{var}'.\n")

        line: list[str] = basic.strip().split(' ')

        if len(line) < 3:
            raise ValueError(f"Error: Missing hub value in '{var}'.\n")
        name = line[0]

        try:
            x = int(line[1])
            y = int(line[2])
        except ValueError:
            raise ValueError(
                "Error: Hub coordinates must be integers.\n"
                ) from None

        color: str = "black"
        zone: str = "normal"
        max_drone = 1

        zone_type: list[str] = ["normal", "blocked", "restricted", "priority"]
        metadata: list[str] = data.strip("[]").split(" ")
        for item in metadata:
            contents: list[str] = item.split('=')
            if len(contents) != 2:
                raise ValueError("Error: Missing '=' or "
                                 f"missing value inside '{item}' "
                                 f"in {var}.\n")

            if contents[0] == 'color':
                if not contents[1].isalpha():
                    raise ValueError(
                        f"Error: Invalid color '{contents[1]} "
                        f"in {var}'.\n")
                if contents[1] == 'rainbow':
                    color = 'green'
                else:
                    color = contents[1]
            elif contents[0] == 'zone':
                if not (
                    contents[1].isalpha() and contents[1] in zone_type
                        ):
                    raise ValueError(
                        f"Error: Invalid zone '{contents[1]} in {var}'.\n")
                zone = contents[1]
            elif contents[0] == 'max_drones':
                try:
                    max_drone = int(contents[1])
                except ValueError:
                    raise ValueError(
                        "Error: Max_drone must be integer.\n") from None
                if max_drone < 1:
                    raise ValueError(
                        "Error: max_drone must be at least 1.\n")
            else:
                raise ValueError(f"Error: Unknown key '{contents[0]}'.\n")

        is_visited = False

        return cls(name, x, y, color, zone, max_drone, is_visited)


class Connection():
    def __init__(self, a: Hub, b: Hub, max_link_capacity: int):
        self.a = a
        self.b = b
        self.max_link_capacity = max_link_capacity

    @classmethod
    def link(
        cls, hub_store: dict[str, Hub], content: dict[str, str]
            ) -> "Connection":
        """
        Connection configuration.
        """

        var = list(content.values())[0]
        line = var.strip().split(' ')

        max_link_capacity = 1
        a: Hub | None = None
        b: Hub | None = None

        if not line:
            raise ValueError(
                "Error: Connection declared with missing value.\n")
        elif len(line) > 2:
            raise ValueError(f"Error: Invalid value in {var}.\n")
        else:
            data = line[0].strip().split('-')
            if len(data) != 2:
                raise ValueError("Error: Invalid connection "
                                 f"in line '{var}'.\n")
            if data[0] in hub_store.keys():
                a = hub_store[data[0]]
            else:
                raise AttributeError(f"Unknown hub in '{var}'.\n")
            if data[1] in hub_store.keys():
                b = hub_store[data[1]]
            else:
                raise AttributeError(f"Unknown hub in '{var}'.\n")

            if len(line) == 2:
                new_data: str = line[1]
                if not (new_data.startswith('[') and new_data.endswith(']')):
                    raise ValueError(
                        f"Error: Unknown value in '{var}'.\n")
                metadata: list[str] = new_data.strip('[]').split('=')
                if len(metadata) != 2:
                    raise ValueError("Error: Missing '=' or "
                                     f"missing value inside '{var}'.\n")
                key, value = metadata
                if key == "max_link_capacity":
                    try:
                        max_link_capacity = int(value)
                    except ValueError:
                        raise ValueError(
                            "Error: max_link_capacity must be integer.\n"
                            ) from None
                    if max_link_capacity < 1:
                        raise ValueError(
                            "Error: max_link_capacity must be at least 1.\n")
                else:
                    raise ValueError(f"Error: Unkown key '{key}' in '{var}'`.")

        return cls(a, b, max_link_capacity)


class Map():
    def __init__(self, nb_drones: int, hubs: dict[str, Hub],
                 connections: list[Connection], start: Hub, end: Hub):
        self.nb_drones = nb_drones
        self.hubs = hubs
        self.connections = connections
        self.start = start
        self.end = end

    @classmethod
    def config(
        cls, raw_data: list[dict[str, str]],
        hub_data: list[dict[str, str]],
        contacts: list[dict[str, str]]
                ) -> "Map":
        """
        Configuration of the whole map.
        """

        nb_drones = 1
        if 'nb_drones' in raw_data[0].keys():
            try:
                nb_drones = int(raw_data[0]['nb_drones'])
                if nb_drones <= 0:
                    raise Exception("Error: nb_drones must be positive "
                                    "and at least 1.\n")
            except ValueError:
                raise ValueError(
                    "Error: 'nb_drones' must be a positive integer.\n")
        else:
            raise ValueError("Error: 'nb_drones' must be defined in the "
                             "first line of the map.\n")

        hubs: dict[str, Hub] = {}
        for item in hub_data:
            hub = Hub.host(item)
            hubs[hub.name] = hub

        connections: list[Connection] = []
        seen: set[tuple[str, ...]] = set()
        for item in contacts:
            temp = Connection.link(hubs, item)
            if tuple(sorted([temp.a.name, temp.b.name])) in seen:
                raise ValueError("Error: Connection duplicate found in line "
                                 f"'{item}'.\n")
            seen.add(tuple(sorted([temp.a.name, temp.b.name])))
            connections.append(temp)

        start: Hub | None = None
        end: Hub | None = None
        for item in hub_data:
            if "start_hub" in item:
                start = Hub.host(item)
            elif "end_hub" in item:
                end = Hub.host(item)

        if start is None:
            raise ValueError("Error: There must be exactly one start_hub.")
        if end is None:
            raise ValueError("Error: There must be exactly one start_hub.")

        start.max_drone = nb_drones
        end.max_drone = nb_drones

        return cls(nb_drones, hubs, connections, start, end)

    @staticmethod
    def find_neighbors(
        connections: list[Connection],
        hubs: dict[str, Hub]
                    ) -> dict[str, list[Hub]]:

        neighbors: dict[str, list[Hub]] = {}
        for home in hubs.keys():
            lists: list[Hub] = []
            for path in connections:
                if home == path.a.name:
                    lists.append(path.b)
                elif home == path.b.name:
                    lists.append(path.a)
            neighbors[home] = lists

        return neighbors


class Drone:
    def __init__(self, name: str, index: int, in_transit: bool,
                 delivered: bool, path: list[str]):

        self.name = name
        self.index = index
        self.in_transit = in_transit
        self.delivered = delivered
        self.path = path

        self.position: str = path[index]
        self.target: str = path[index + 1]
        self.remaining: int = len(path) - 1 - index
        self.link: Connection | None = None

    @classmethod
    def config_drone(cls, num: int, path: list[str]) -> "Drone":
        if not path:
            raise ValueError("No path found.")
        name = "D" + str(num)
        index = 0
        in_transit = False
        delivered = False

        return cls(name, index, in_transit, delivered, path)
