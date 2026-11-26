import pygame
from .config import Map, Drone
from typing import Any

class Visual():
    @staticmethod
    def coord_conversion(map: Map, width: int,
                         heigth: int, margin: int) -> None:
        hubs = map.hubs
        store_x: list[int] = [hubs[hub].x for hub in hubs]
        store_y: list[int] = [hubs[hub].y for hub in hubs]
        x_max = max(store_x)
        y_min = min(store_y)
        y_max = max(store_y)

        count = 0
        for n in range(y_min, y_max + 1):
            count += 1

        index_x = round(width // x_max)
        index_y = round(heigth // count)

        if index_x < index_y:
            index = index_x
        else:
            index = index_y

        middle = heigth // 2
        for hub in hubs:
            hubs[hub].x = margin + (index * hubs[hub].x)
            hubs[hub].y = middle + (index * hubs[hub].y * (-1))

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

        Visual.coord_conversion(map, surface, heigth, margin=100)
        for link in connections:
            pygame.draw.line(window, "grey",
                             [link.a.x, link.a.y],
                             [link.b.x, link.b.y], 3)

        for host in hubs:
            pygame.draw.circle(window, hubs[host].color,
                               [hubs[host].x, hubs[host].y], 10, 0)

        # running = True
        Visual.draw_drones(window, drones, map, gps)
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
    def draw_drones(window: Any, drones: list[Drone], map: Map, gps: list[list[str]]) -> None:
        hubs = map.hubs
        for id in drones:
            if id.position in hubs:
                pygame.draw.circle(window, 'black',
                                   [hubs[id.path[0]].x, hubs[id.path[0]].y],
                                   5, 0)
        for o in Visual.get_v(gps):
            # print(o)

            if hubs.get(o[1]):
                pygame.draw.circle(window, 'black',
                                    [hubs[o[1]].x, hubs[o[1]].y],
                                    5, 0)