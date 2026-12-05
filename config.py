"""Configure hubs, connections, drones, and the whole map."""


class Hub():
    """Represent one zone of the map.

    Attributes:
        name (str): Unique hub name.
        x (int): Horizontal map coordinate.
        y (int): Vertical map coordinate.
        color (str): Display color.
        zone (str): Zone type: normal, blocked, restricted, or priority.
        max_drone (int): Maximum number of drones allowed in the hub.
        is_visited (bool): Whether a search has already visited the hub.
        next_hub (list[str]): Names of hubs reachable from this one.
        cost (int | float): Best known path cost toward this hub.
    """

    def __init__(self, name: str, x: int, y: int, color: str,
                 zone: str, max_drone: int, is_visited: bool):
        """Store the identity, position, and capacity of a hub.

        Args:
            name (str): Unique hub name.
            x (int): Horizontal map coordinate.
            y (int): Vertical map coordinate.
            color (str): Display color.
            zone (str): Zone type: normal, blocked, restricted, or priority.
            max_drone (int): Maximum number of drones allowed in the hub.
            is_visited (bool): Whether a search has already visited the hub.
        """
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
        """Build a hub from one parsed map line.

        Args:
            content (dict[str, str]): One map entry, keyed by its line type.

        Returns:
            Hub: The hub described by the line.

        Raises:
            ValueError: If coordinates, metadata, or the zone type are invalid.
        """
        line_number = content['line']
        var = next(value for key, value in content.items() if key != 'line')
        index = var.find("[")
        basic: str = var[:index]
        data = var[index:]
        if not (data.startswith('[') and data.endswith(']')):
            raise ValueError(
                f"Error: Invalid value '{data}' in line '{line_number}'.\n")

        line: list[str] = basic.strip().split(' ')

        if len(line) < 3:
            raise ValueError("Error: Missing hub value "
                             f"in line '{line_number}'.\n")
        name = line[0]

        try:
            x = int(line[1])
            y = int(line[2])
        except ValueError:
            raise ValueError(
                "Error: Hub coordinates must be integers "
                f"in line {line_number}\n") from None

        color: str = "black"
        zone: str = "normal"
        max_drone = 1

        zone_type: list[str] = ["normal", "blocked", "restricted", "priority"]
        meta: list[str] = data.strip("[]").split()
        meta_string: str = " ".join(meta)
        metadata: list[str] = meta_string.split()
        for item in metadata:
            contents: list[str] = item.split('=')
            if len(contents) != 2:
                raise ValueError("Error: Missing or Invalid value "
                                 f"inside '{item}' in line {line_number}.\n")

            if contents[0] == 'color':
                if not contents[1].isalpha():
                    raise ValueError(
                        f"Error: Invalid color '{contents[1]} "
                        f"in line {line_number}'.\n")
                if contents[1] == 'rainbow':
                    color = 'green'
                else:
                    color = contents[1]
            elif contents[0] == 'zone':
                if not (
                    contents[1].isalpha() and contents[1] in zone_type
                        ):
                    raise ValueError(
                        f"Error: Invalid zone '{contents[1]} "
                        f"in line {line_number}'.\n")
                zone = contents[1]
            elif contents[0] == 'max_drones':
                try:
                    max_drone = int(contents[1])
                except ValueError:
                    raise ValueError(
                        "Error: Max_drone must be integer "
                        f"in line {line_number}.\n") from None
                if max_drone < 1:
                    raise ValueError(
                        "Error: max_drone must be at least 1 "
                        f"in line {line_number}.\n")
            else:
                raise ValueError(f"Error: Unknown key '{contents[0]}' "
                                 f"in line {line_number}.\n")

        is_visited = False

        return cls(name, x, y, color, zone, max_drone, is_visited)


class Connection():
    """Represent a bidirectional link between two hubs.

    Attributes:
        a (Hub): First endpoint of the link.
        b (Hub): Second endpoint of the link.
        max_link_capacity (int): Maximum drones that may enter the link
            during one turn.
    """

    def __init__(self, a: Hub, b: Hub, max_link_capacity: int):
        """Store the two endpoints and the link capacity.

        Args:
            a (Hub): First endpoint of the link.
            b (Hub): Second endpoint of the link.
            max_link_capacity (int): Maximum drones that may enter the link
                during one turn.
        """
        self.a = a
        self.b = b
        self.max_link_capacity = max_link_capacity

    @classmethod
    def link(
        cls, hub_store: dict[str, Hub], content: dict[str, str]
            ) -> "Connection":
        """Build a connection from one parsed map line.

        Args:
            hub_store (dict[str, Hub]): Hubs already created, keyed by name.
            content (dict[str, str]): One map entry, keyed by its line type.

        Returns:
            Connection: The link described by the line.

        Raises:
            ValueError: If the line or its capacity is invalid.
            AttributeError: If either endpoint name is unknown.
        """
        line_number = content['line']
        var = next(value for key, value in content.items() if key != 'line')
        line = var.strip().split(' ', 1)

        max_link_capacity = 1
        a: Hub | None = None
        b: Hub | None = None

        if not line:
            raise ValueError(
                "Error: Connection declared with missing value "
                f"in line {line_number}.\n")
        elif len(line) > 2:
            raise ValueError(f"Error: Invalid value in line {line_number}.\n")
        else:
            data = line[0].strip().split('-')
            if len(data) != 2:
                raise ValueError("Error: Invalid connection "
                                 f"in line '{line_number}'.\n")
            if data[0] in hub_store.keys():
                a = hub_store[data[0]]
            else:
                raise AttributeError(f"Unknown hub in line '{line_number}'.\n")
            if data[1] in hub_store.keys():
                b = hub_store[data[1]]
            else:
                raise AttributeError(f"Unknown hub in line '{line_number}'.\n")

            if len(line) == 2:
                new_data: str = line[1]
                if not (new_data.startswith('[') and new_data.endswith(']')):
                    raise ValueError(
                        f"Error: Unknown value in line '{line_number}'.\n")
                metadata: list[str] = new_data.strip('[]').split('=')
                if len(metadata) != 2:
                    raise ValueError("Error: Missing or invalid value "
                                     f"inside line '{line_number}'.\n")
                key, value = metadata
                if key == "max_link_capacity":
                    try:
                        max_link_capacity = int(value)
                    except ValueError:
                        raise ValueError(
                            "Error: max_link_capacity must be integer "
                            f"in line {line_number}.\n") from None
                    if max_link_capacity < 1:
                        raise ValueError(
                            "Error: max_link_capacity must be at least 1 "
                            f"in line {line_number}.\n")
                else:
                    raise ValueError(f"Error: Unkown key '{key}' "
                                     f"in line '{line_number}'`.")

        return cls(a, b, max_link_capacity)


class Map():
    """Hold the hubs, links, and drone count of one simulation.

    Attributes:
        nb_drones (int): Number of drones that must reach the end.
        hubs (dict[str, Hub]): Hubs keyed by name.
        connections (list[Connection]): Links between hubs.
        start (Hub): Departure hub.
        end (Hub): Destination hub.
    """

    def __init__(self, nb_drones: int, hubs: dict[str, Hub],
                 connections: list[Connection], start: Hub, end: Hub):
        """Store the parsed map.

        Args:
            nb_drones (int): Number of drones that must reach the end.
            hubs (dict[str, Hub]): Hubs keyed by name.
            connections (list[Connection]): Links between hubs.
            start (Hub): Departure hub.
            end (Hub): Destination hub.
        """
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
        """Build the map from the parsed file sections.

        Args:
            raw_data (list[dict[str, str]]): Every kept line of the map file.
            hub_data (list[dict[str, str]]): Hub, start, and end lines.
            contacts (list[dict[str, str]]): Connection lines.

        Returns:
            Map: The configured map. Start and end accept every drone.

        Raises:
            ValueError: If the drone count, a hub, or a connection is invalid.
            Exception: If nb_drones is not a positive integer.
        """
        nb_drones = 1
        if 'nb_drones' in raw_data[0].keys():
            try:
                nb_drones = int(raw_data[0]['nb_drones'])
                if nb_drones <= 0:
                    raise Exception("Error: nb_drones must be positive "
                                    "and at least 1 in line "
                                    f"{raw_data[0]['line']}.\n")
            except ValueError:
                raise ValueError(
                    "Error: 'nb_drones' must be a positive integer "
                    f"in line {raw_data[0]['line']}.\n")
        else:
            raise ValueError("Error: 'nb_drones' must be defined in the "
                             "first line of the map in line "
                             f"{raw_data[0]['line']}.\n")

        hubs: dict[str, Hub] = {}
        coords: dict[tuple[int, int], str] = {}
        for item in hub_data:
            hub = Hub.host(item)
            pos = (hub.x, hub.y)
            if pos in coords:
                raise ValueError(f"Error: Hubs '{coords[pos]}' and"
                                 f" '{hub.name}' share the same coordinates"
                                 f" {pos}.\n")
            coords[pos] = hub.name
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
        """List the hubs reachable from each hub.

        Args:
            connections (list[Connection]): Links of the map.
            hubs (dict[str, Hub]): Hubs keyed by name.

        Returns:
            dict[str, list[Hub]]: Neighboring hubs for each hub name.
        """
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
    """Represent one drone moving along a path of hub names.

    Attributes:
        id (str): Drone identifier, such as D0.
        index (int): Index of the current hub in the path.
        in_transit (bool): Whether the drone is crossing a restricted link.
        delivered (bool): Whether the drone has reached the end hub.
        path (list[str]): Planned hub names from the start to the end.
        position (str): Name of the hub currently occupied.
        target (str): Name of the next hub on the path.
        remaining (int): Number of hubs left after the current one.
        link (Connection | None): Link being crossed while in transit.
    """

    def __init__(self, id: str, index: int, in_transit: bool,
                 delivered: bool, path: list[str]):
        """Place a drone on its path.

        Args:
            id (str): Drone identifier, such as D0.
            index (int): Index of the current hub in the path.
            in_transit (bool): Whether the drone is crossing a restricted link.
            delivered (bool): Whether the drone has reached the end hub.
            path (list[str]): Planned hub names from the start to the end.
        """
        self.id = id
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
        """Create a drone waiting at the first hub of a path.

        Args:
            num (int): Drone number, used to build its identifier.
            path (list[str]): Planned hub names from the start to the end.

        Returns:
            Drone: A drone that is not in transit and not delivered.

        Raises:
            ValueError: If the path is empty.
        """
        if not path:
            raise ValueError("No path found.")
        id = "D" + str(num)
        index = 0
        in_transit = False
        delivered = False

        return cls(id, index, in_transit, delivered, path)
