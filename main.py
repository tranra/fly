"""Main function to run the program."""

from utils import Tools
from map import map_choice
from config import Hub, Map, Drone
import re
from path_finding import Test
from visual import HubForVisual, VisualTools


if __name__ == "__main__":
    tool = Tools()
    # try:
    # path = choose_map()
    path = map_choice()
    data = tool.get_data(path)
    # print(f"data: {data}\n")
    # for i in data:
    #     print(f"i: {i}")
    hub_data = tool.get_hub_data(data)
    # print(f"hub_data: {hub_data}\n")

    connex_data = tool.get_connection_data(data)
    # print("Connection:")
    # for item in connex_data:
    #     print(item)

    print()
    hub_store: dict[str, Hub] = {}
    check_hub_name: list[str] = []
    for item in hub_data:
        # print(f"{item}")
        hub = Hub.host(item)
        # print(f"name: {hub.name}", end=", ")
        # print(f"x: {hub.x}", end=", ")
        # print(f"y: {hub.y}", end=", ")
        # print(f"zone: {hub.zone}", end=", ")
        # print(f"color: {hub.color}", end=", ")
        # print(f"max_drone: {hub.max_drone}\n")
        if hub.name in check_hub_name:
            raise ValueError("Error: Repetitive hub name "
                             f"in line '{item}'.\n")
        if re.search(r'[- ]', hub.name):
            raise ValueError(f"Error: Invalid zone name in line '{item}'")
        check_hub_name.append(hub.name)
        hub_store[hub.name] = hub
        # print(f"test: {hub_store[hub.name].x}")
        # print(f"name: {hub.name}")
        # print(f"coords: {hub.x}, {hub.y}")
        # print(f"color: {hub.color}")
        # print(f"zone: {hub.zone}")
        # print(f"max_drone: {hub.max_drone}\n")

        # print(f"hub_store: {hub_store[hub.name].name}")
    # print()
    # for var in connex_data:
    #     contact = Connection.link(hub_store, var)
    #     print(f"Capacity: {contact.max_capacity}")
    #     print(f"a:{contact.a.name}")
    #     print(f"b:{contact.b.name}")

    # print()
    map = Map.config(data, hub_data, connex_data)
    # print(f"map: {map.nb_drones}")
    # print(f"hosts: {map.hubs['start'].name}")

    # for link in map.connections:
    #     print(f"Capacity: {link.max_capacity}")
    #     print(f"a:{link.a.name}")
    #     print(f"b:{link.b.name}")

    # print()
    config = map.config(data, hub_data, connex_data)
    # print(config.nb_drones)
    # print(config.start.name)
    # print("\n\n")
    neighbors = map.find_neighbors(map.connections, map.hubs)
    # print(f"neighbors: {neighbors}")
    # print("Neigbors:")
    # for key in neighbors:
    #     print(f"hub: {key}")
    #     for item in neighbors[key]:
    #         print(f"v: {item.name}")
    print()

    # road = Path.bsf(map, neighbors)
    # print("\nPath:")
    # for item in road:
    #     print(item.name, end=' ')

    algo = Test()
    way = algo.use_dijkstra(map, neighbors, map.start)
    # print(f"Path: {way}\n")

    # drone = Drone()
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
        # print(location)
        for c in drones_gps[i]:
            print(c, end=" ")
        print()

    # for i in range(len(drones_gps)):
    #     print(drones_gps[i])
    #     for d in drones_gps[i]:
    #         var:list[str] = d.split('-')
    #         # print(item)
    #         # if var[1] in hub_store:
    #         #     print(hub_store[var[1]].x, hub_store[var[1]].y)

    #         print(var)

    print(f"\nNumber of turns:{turn}")

    width = 1400
    heigth = 600
    pygame_hubs: list[HubForVisual] = []
    for host in map.hubs.values():
        v_hub = HubForVisual.coord_conversion(
            map, host, width, heigth, drones, margin=100)
        pygame_hubs.append(v_hub)

    shots = VisualTools.turn_shot(drones_gps, drones)
    # for i in range(len(shot)):
    #     print(f"turn{i}: {shot[i]}")
    #     for drone in drones:
    #         DroneForVisual.to_pixel(shot[i], drone, pygame_hubs)

    VisualTools.draw_map(map, pygame_hubs, shots, drones)
# except Exception as e:
#     print(e)
