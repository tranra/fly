import pygame
from .config import Map, Drone
from typing import Any

class Simulator():
    def __init__(self, name: str, px: int, py: int):
        self.name = name
        self.px = px
        self.py = py

    @staticmethod
    def coord_conversion(map: Map, width: int,
                         heigth: int, margin: int
                         ) -> dict[str, tuple[int, int]]:
        hubs = map.hubs
        store_x: list[int] = [hubs[hub].x for hub in hubs]
        store_y: list[int] = [hubs[hub].y for hub in hubs]
        x_max = max(store_x)
        x_min = min(store_x)
        y_min = min(store_y)
        y_max = max(store_y)
        coordinates: dict[str, tuple[int, int]] = {}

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
        for hub in hubs:
            px = margin + (hubs[hub].x - x_min) * index + (free_w - x_range * index) // 2
            py = margin + (y_max - hubs[hub].y) * index + (free_h - y_range * index) // 2
            temp: tuple[int, int] = px, py
            coordinates[hub] = temp

        return coordinates

    @staticmethod
    def draw_map(map: Map, gps: list[list[str]], drones: list[Drone]) -> None:
        connections = map.connections
        hubs = map.hubs

        pygame.init()
        width = 1400
        heigth = 600
        surface = width - 200

        window = pygame.display.set_mode((width, heigth))
        pygame.display.set_caption("FLY_IN")

        window.fill("white")
        pygame.display.flip()

        coordinates: dict[str, tuple[int, int]] = (
            Simulator.coord_conversion(map, surface, heigth, margin=100))

        for link in connections:
            x_a = coordinates[link.a.name][0]
            y_a = coordinates[link.a.name][1]
            x_b = coordinates[link.b.name][0]
            y_b = coordinates[link.b.name][1]
            pygame.draw.line(window, "grey", [x_a, y_a], [x_b, y_b], 3)

        for host in hubs:
            x = coordinates[host][0]
            y = coordinates[host][1]
            pygame.draw.circle(window, hubs[host].color, [x, y], 10, 0)

        # running = True
        Simulator.draw_drones(window, drones, map, gps, coordinates)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    # running = False
                    pygame.quit()
                    quit()
            pygame.display.update()

    @staticmethod
    def get_v(gps) -> list[list[str]]:
        lst: list[list[str]] = []
        for i in range(len(gps)):
            # print(gps[i])
            for d in gps[i]:
                lst.append(d.split('-'))
        return lst

    @staticmethod
    def draw_drones(window: Any, drones: list[Drone],
                    map: Map, gps: list[list[str]],
                    coordinates: dict[str, tuple[int, int]]) -> None:
        hubs = map.hubs
        for id in drones:
            x = coordinates[id.path[0]][0]
            y = coordinates[id.path[0]][1]
            pygame.draw.circle(window, 'black', [x, y], 5, 0)

        # for o in Simulator.get_v(gps):
        #     # print(o)
        #     if hubs.get(o[1]):
        #         pygame.draw.circle(window, 'black',
        #                             [hubs[o[1]].x, hubs[o[1]].y],
        #                             5, 0)
