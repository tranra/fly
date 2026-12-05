"""Run one simulation from the map chosen on the command line."""

from utils import Tools
from map import map_choice
from config import Hub, Map, Drone
import re
from path_finding import Algos
from visual import HubForVisual, VisualTools
import sys


if __name__ == "__main__":
    tool = Tools()
    try:
        path = map_choice()
        data = tool.get_data(path)
        hub_data = tool.get_hub_data(data)
        connex_data = tool.get_connection_data(data)

        print()
        hub_store: dict[str, Hub] = {}
        check_hub_name: list[str] = []
        for item in hub_data:
            hub = Hub.host(item)
            if hub.name in check_hub_name:
                raise ValueError("Error: Repetitive hub name "
                                 f"in line '{item}'.\n")
            if re.search(r'[- ]', hub.name):
                raise ValueError(f"Error: Invalid zone name in line '{item}'")
            check_hub_name.append(hub.name)
            hub_store[hub.name] = hub
        map = Map.config(data, hub_data, connex_data)
        config = map.config(data, hub_data, connex_data)
        neighbors = map.find_neighbors(map.connections, map.hubs)
        print()

        algo = Algos()
        way = algo.use_dijkstra(map, neighbors, map.start)
        drones: list[Drone] = []
        for i in range(map.nb_drones):
            if way:
                vehicule = Drone.config_drone(i, way)
                drones.append(vehicule)

        turn = 0
        start_state: list[str] = [
            f"{drone.id}-{drone.path[0]}" for drone in drones]
        drones_gps: list[list[str]] = [start_state]

        while not all(drone.delivered for drone in drones):
            drones_gps.append(algo.play_turn(drones, map, neighbors))
            turn += 1

        for i in range(1, len(drones_gps)):
            for c in drones_gps[i]:
                print(c, end=" ")
            print()

        print(f"\nNumber of turns:{turn}")

        width = 1400
        heigth = 600
        pygame_hubs: list[HubForVisual] = []
        for host in map.hubs.values():
            v_hub = HubForVisual.coord_conversion(
                map, host, width, heigth, drones, margin=100)
            pygame_hubs.append(v_hub)

        shots = VisualTools.turn_shot(drones_gps, drones)
        VisualTools.draw_map(map, pygame_hubs, shots, drones)
    except Exception as e:
        print(e, file=sys.stderr)
        sys.exit(1)
