import pygame
from .config import Map, Drone, Hub
from typing import Any

class Simulator():
    def __init__(self, name: str, px: int, py: int,
                 color: str, v_drones: list[Drone]):
        self.name = name
        self.px = px
        self.py = py
        self.color = color
        self.v_drones = v_drones

    @classmethod
    def coord_conversion(cls, map: Map, hub: Hub, width: int,
                         heigth: int, drones: list[Drone], margin: int,
                         ) -> "Simulator":
        hubs = map.hubs
        store_x: list[int] = [hubs[hub].x for hub in hubs]
        store_y: list[int] = [hubs[hub].y for hub in hubs]
        x_max = max(store_x)
        x_min = min(store_x)
        y_min = min(store_y)
        y_max = max(store_y)
        # coordinates: dict[str, tuple[int, int]] = {}

        # count = 0
        # for n in range(y_min, y_max + 1):
        #     count += 1

        # index_x = round(width // x_max)
        # index_y = round(heigth // count)

        # if index_x < index_y:
        #     index = index_x
        # else:
        #     index = index_y

        # middle = (heigth // 2)
        # for hub in hubs:
        #     x = margin + (index * hubs[hub].x)
        #     y = (middle + (middle // 3)) + (index * hubs[hub].y * (-1))
        #     temp: tuple[int, int] = x, y
        #     coordinates[hub] = temp

        free_w = width - margin
        free_h = heigth - margin
        x_range = x_max - x_min
        y_range = y_max - y_min

        index = min(free_w // max(x_range, 1), free_h // max(y_range, 1))
        px = margin + (hub.x - x_min) * index + (free_w - x_range * index) // 2
        py = margin + (y_max - hub.y) * index + (free_h - y_range * index) // 2

        v_drones: list[Drone] = []
        for id in drones:
            if id.path[0] in hubs:
                v_drones.append(id)

        return cls(hub.name, px, py, hub.color, v_drones)

    # @staticmethod
    # def draw_drones(window: Any, drones: list[Drone],
    #                 map: Map, gps: list[list[str]],
    #                 pygame_hubs: list[Simulator]) -> None:
    #     hubs = map.hubs
    #     for id in drones:
    #         x = coordinates[id.path[0]][0]
    #         y = coordinates[id.path[0]][1]
    #         pygame.draw.circle(window, 'black', [x, y], 5, 0)

        # for o in Simulator.get_v(gps):
        #     # print(o)
        #     if hubs.get(o[1]):
        #         pygame.draw.circle(window, 'black',
        #                             [hubs[o[1]].x, hubs[o[1]].y],
        #                             5, 0)


    # @staticmethod
def draw_map(map: Map, pygame_hubs: list[Simulator]) -> None:
    connections = map.connections
    hubs = map.hubs

    pygame.init()
    width = 1400
    heigth = 600
    # surface = width - 200

    window = pygame.display.set_mode((width, heigth))
    pygame.display.set_caption("FLY_IN")

    window.fill("white")
    pygame.display.flip()

    # coordinates: dict[str, tuple[int, int]] = (
    #     Simulator.coord_conversion(map, surface, heigth, margin=100))

    # for link in connections:
    #     x_a = coordinates[link.a.name][0]
    #     y_a = coordinates[link.a.name][1]
    #     x_b = coordinates[link.b.name][0]
    #     y_b = coordinates[link.b.name][1]
    #     pygame.draw.line(window, "grey", [x_a, y_a], [x_b, y_b], 3)

    # for host in hubs:
    #     x = coordinates[host][0]
    #     y = coordinates[host][1]
    #     pygame.draw.circle(window, hubs[host].color, [x, y], 10, 0)

    # # running = True
    # Simulator.draw_drones(window, drones, map, gps, coordinates)

    # pygame_hubs: list[Simulator] = []
    # for host in hubs:
    #     hub = Simulator.coord_conversion(map, hubs[host],
    #                                         width, heigth, drones, margin=100)
    #     pygame_hubs.append(hub)

    hubs_by_name = {hub.name: hub for hub in pygame_hubs}
    for link in connections:
        hub_a = hubs_by_name.get(link.a.name)
        hub_b = hubs_by_name.get(link.b.name)
        if hub_a is None or hub_b is None:
            continue
        pygame.draw.line(
            window, 'grey',
            [hub_a.px, hub_a.py],
            [hub_b.px, hub_b.py],
            3,
        )

    for hub in pygame_hubs:
        pygame.draw.circle(window, hub.color, [hub.px, hub.py], 10, 0)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # running = False
                pygame.quit()
                quit()
        pygame.display.update()

    # @staticmethod
    # def get_v(gps) -> list[list[str]]:
    #     lst: list[list[str]] = []
    #     for i in range(len(gps)):
    #         # print(gps[i])
    #         for d in gps[i]:
    #             lst.append(d.split('-'))
    #     return lst

