from .config import Map, Hub, Connection


class Path():
    """
    Find the path from the start point to the end point.
    """

    @staticmethod
    def bsf(
        data: Map, community: dict[str, list[Hub]]
                ) -> list[Hub]:
        """
        BFS: queue FIFO
        """

        alpha: Hub = data.start
        omega: Hub = data.end
        links: list[Connection] = data.connections

        turn: int = 0
        queues: list[Hub] = []
        host = alpha
        path: list[Hub] = []

        zones: dict[str, int] = {
            "normal": 1,
            "priority": 1,
            "restricted": 2}

        while host != omega:
            print(f"current host: {host.name}")
            host.is_visited = True
            neighbors: list[Hub] = community[host.name]
            for home in neighbors:
                for line in links:
                    if not home.is_visited and line.b == home:
                        queues.append(home)
                        home.is_visited = True
                        path.append(host)
                    else:
                        continue
            if queues:
                host = queues.pop(0)
                print(f"next host: {host.name}")
                turn += zones[host.zone]
            else:
                break
        print("\nPath:")
        for item in set(path):
            print(item.name)

        return path

    @staticmethod
    def turn_cost(data: Map, a: Hub, b: Hub) -> int:
        links = data.connections
        hubs = data.hubs
        community = data.find_neighbors(links, hubs)
        turn: int = 0
        queues: list[Hub] = []
        host = a

        zones: dict[str, int] = {
            "normal": 1,
            "priority": 1,
            "restricted": 2,
            "blocked": 0}

        while host != b:
            print(f"current host: {host.name}")
            neighbors: list[Hub] = community[host.name]
            for home in neighbors:
                for line in links:
                    if line.b == home:
                        queues.append(home)
                    else:
                        continue
            if queues:
                values: list[int] = []
                turn_count: dict[Hub, int] = {}
                for item in queues:
                    if item.zone == "blocked":
                        queues.remove(item)
                    else:
                        turn_count.update({item: zones[item.zone]})
                        values.append(turn_count[item])
                        print(f"zone value: {zones[item.zone]}")

                _min: int = min(values)
                for next_host in turn_count:
                    if _min == turn_count[next_host]:
                        if host == data.start:
                            turn = _min
                        else:
                            turn += _min
                        host = next_host

                # host = queues.pop(0)
                # if host.zone == "blocked":
                #     host = queues.pop(0)
                # print(f"next host: {host.name}")
                # turn += zones[host.zone]
            else:
                break

        return turn
