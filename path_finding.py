"""Class that contains pathfinding and routing management algorithms."""

from config import Map, Hub, Drone, Connection


class Test:
    """Find paths and move the drones for one simulation turn."""

    @staticmethod
    def turn_cost(hub: Hub) -> int:
        """Return the number of turns required to enter a hub.

        Args:
            hub (Hub): Hub being entered.

        Returns:
            int: 1 for a normal or priority hub, 2 for a restricted hub.
        """
        zone: dict[str, int] = {'normal': 1,
                                'priority': 1,
                                'restricted': 2}
        for type_ in zone:
            if hub.zone == type_:
                cost = zone[type_]
        return cost

    @staticmethod
    def use_dijkstra(
      data: Map, neighbors: dict[str, list[Hub]],
      start: Hub, excluded: set[str] | None = None) -> list[str]:
        """Find a minimum-turn path from start to the map end.

        A priority hub wins when two paths have the same turn cost.
        Blocked hubs are ignored.

        Args:
            data (Map): Map that provides the end hub and every hub.
            neighbors (dict[str, list[Hub]]): Hubs reachable from each hub.
            start (Hub): Hub where the search begins.
            excluded (set[str] | None): Hub names that the path must avoid.

        Returns:
            list[str]: Hub names from start to the end. Empty when no path
                reaches the end.
        """
        costs: dict[str, int | float] = {}
        parents: dict[str, str | None] = {}
        priorities: dict[str, int] = {}
        unvisited: dict[str, int | float] = {start.name: 0}
        done: set[str] = set()
        skip: set[str] = excluded if excluded is not None else set()

        for name in data.hubs:
            costs[name] = float('inf')
            parents[name] = None
            priorities[name] = 0
        costs[start.name] = 0

        while unvisited:
            min_cost = min(unvisited.values())
            for item in unvisited:
                if min_cost == unvisited[item]:
                    current = item
                    break

            done.add(current)
            parent_cost = unvisited.pop(current)
            for host in neighbors.get(current, []):
                if (host.zone == "blocked" or host.name in skip
                   or host.name in done):
                    continue
                turn = parent_cost + Test.turn_cost(host)
                bonus = priorities[current]
                if host.zone == "priority":
                    bonus += 1
                if turn < costs[host.name] or (
                  turn == costs[host.name] and
                  bonus > priorities[host.name]):
                    costs[host.name] = turn
                    priorities[host.name] = bonus
                    unvisited[host.name] = turn
                    parents[host.name] = current

        if costs[data.end.name] == float('inf'):
            return []

        child = data.end.name
        path: list[str] = [child]
        while True:
            parent = parents.get(child)
            if parent is None:
                break
            path.insert(0, parent)
            child = parent

        return path

    @staticmethod
    def path_turns(path: list[str], hubs: dict[str, Hub]) -> int | float:
        """Sum the turn cost of every hub entered by a path.

        Args:
            path (list[str]): Hub names. The first hub is the current one
                and is not counted.
            hubs (dict[str, Hub]): Hubs keyed by name.

        Returns:
            int | float: Total turns needed to walk the path.
        """
        return sum(Test.turn_cost(hubs[name]) for name in path[1:])

    @staticmethod
    def play_turn(
        drones: list[Drone], map: Map,
        neighbors: dict[str, list[Hub]]
                ) -> list[str]:
        """Move every drone that can move during one turn.

        Drones already in transit arrive first. The others leave in order
        of remaining distance. A full hub or link makes the drone wait, or
        take another path when that path costs at most one extra turn.

        Args:
            drones (list[Drone]): Drones of the simulation.
            map (Map): Map that provides hubs, links, and the end hub.
            neighbors (dict[str, list[Hub]]): Hubs reachable from each hub.

        Returns:
            list[str]: Moves of this turn. Each item is "id-hub" or
                "id-hub_a-hub_b" while the drone is in transit.

        Raises:
            ValueError: If a drone position is missing from its path, has
                no next hub, or has no connection to that hub.
        """
        hubs = map.hubs
        links = map.connections

        occupancy: dict[str, int] = {}
        reserved: dict[str, int] = {}
        link_use: dict[Connection, int] = {}
        location: list[str] = []

        for hub in hubs:
            occupancy[hub] = 0
            reserved[hub] = 0

        for link in links:
            link_use[link] = 0

        for drone in drones:
            if not drone.delivered:
                if drone.in_transit and drone.target:
                    reserved[drone.target] += 1
                    if drone.link is not None:
                        link_use[drone.link] += 1
                else:
                    if drone.position:
                        occupancy[drone.position] += 1

        halt: list[dict[Drone, int]] = []
        for drone in drones:
            if not drone.in_transit and not drone.delivered:
                temp: dict[Drone, int] = {}
                temp[drone] = drone.remaining
                halt.append(temp)
        waiting = sorted(halt, key=lambda x: list(x.values())[0])

        for drone in drones:
            if drone.in_transit and drone.target:
                reserved[drone.target] -= 1
                occupancy[drone.target] += 1
                drone.position = drone.target
                drone.in_transit = False
                drone.link = None
                if drone.position == map.end.name:
                    drone.delivered = True
                location.append(drone.id + '-' + drone.position)

        for entry in waiting:
            vehicule = next(iter(entry))
            original_path = vehicule.path
            for attempt in range(2):
                A = vehicule.position
                if A not in vehicule.path:
                    raise ValueError(f"{vehicule.id}: {A} not in its path.")
                idx = vehicule.path.index(A)
                if idx + 1 >= len(vehicule.path):
                    raise ValueError(f"{vehicule.id}: no next hub after {A}")
                B = vehicule.path[idx + 1]
                connection = None
                for link in links:
                    if (A == link.a.name and B == link.b.name) or (
                      B == link.a.name and A == link.b.name):
                        connection = link
                if connection is None:
                    raise ValueError(f"{vehicule.id}: no connection {A}-{B}")

                if B == map.start.name or B == map.end.name:
                    free_hub = float('inf')
                else:
                    free_hub = hubs[B].max_drone - occupancy[B] - reserved[B]
                free_link = connection.max_link_capacity - link_use[connection]

                if (free_hub > 0 and free_link > 0
                   and hubs[B].zone != 'blocked'):
                    occupancy[A] -= 1
                    link_use[connection] += 1

                    if hubs[B].zone == 'restricted':
                        vehicule.in_transit = True
                        vehicule.target = B
                        vehicule.link = connection
                        reserved[B] += 1
                        location.append(vehicule.id + '-' + connection.a.name +
                                        '-' + connection.b.name)
                    else:
                        occupancy[B] += 1
                        vehicule.position = B
                        location.append(vehicule.id + '-' + B)
                        if B == map.end.name:
                            vehicule.delivered = True
                    break

                if attempt == 1:
                    vehicule.path = original_path
                    break
                if B == map.end.name:
                    break

                excluded = {B}
                for h in hubs:
                    if h in hubs:
                        if h in (map.start.name, map.end.name, A):
                            continue
                        if hubs[h].max_drone - occupancy[h] - reserved[h] <= 0:
                            excluded.add(h)

                if A in hubs:
                    start = hubs[A]
                next_path = Test.use_dijkstra(map, neighbors, start, excluded)
                if not next_path:
                    break
                old_turns = Test.path_turns(vehicule.path[idx:], hubs)
                # print(f"\nidxxx: {vehicule.path[idx:]}")
                # print(f"\nbefore idxxx: {vehicule.path[:idx]}")

                new_turns = Test.path_turns(next_path, hubs)
                # print(old_turns, new_turns, idx)
                if new_turns > old_turns + 1:
                    break
                new_path = vehicule.path[:idx] + next_path
                vehicule.path = new_path

        # for drone in drones:
        #     print(drone.id, drone.path)

        return location
