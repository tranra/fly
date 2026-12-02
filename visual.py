"""Classes for visualizing and simulating map and drones routing."""

import pygame
from config import Map, Drone, Hub


class HubForVisual():
    """Represent a hub placed in the pygame window.

    Attributes:
        name (str): Hub name.
        px (int): Horizontal pixel position.
        py (int): Vertical pixel position.
        color (str): Circle color.
        v_drones (list[Drone]): Drones whose path starts on a known hub.
    """

    def __init__(self, name: str, px: int, py: int,
                 color: str, v_drones: list[Drone]):
        """Store the pixel position and color of a hub.

        Args:
            name (str): Hub name.
            px (int): Horizontal pixel position.
            py (int): Vertical pixel position.
            color (str): Circle color.
            v_drones (list[Drone]): Drones whose path starts on a known hub.
        """
        self.name = name
        self.px = px
        self.py = py
        self.color = color
        self.v_drones = v_drones

    @classmethod
    def coord_conversion(cls, map: Map, hub: Hub, width: int,
                         heigth: int, drones: list[Drone],
                         margin: int) -> "HubForVisual":
        """Convert one hub from map coordinates to window pixels.

        The scale keeps every hub inside the window, including the circle
        radius and the margin on both sides.

        Args:
            map (Map): Map whose hubs set the coordinate range.
            hub (Hub): Hub to place.
            width (int): Window width in pixels.
            heigth (int): Window height in pixels.
            drones (list[Drone]): Drones stored on the visual hub.
            margin (int): Empty pixels kept around the drawing.

        Returns:
            HubForVisual: The hub with its pixel position and color.
        """
        hubs = map.hubs
        store_x: list[int] = [hubs[hub].x for hub in hubs]
        store_y: list[int] = [hubs[hub].y for hub in hubs]
        x_max = max(store_x)
        x_min = min(store_x)
        y_min = min(store_y)
        y_max = max(store_y)

        radius = 10
        pad = margin + radius
        usable_w = width - 2 * pad
        usable_h = heigth - 2 * pad
        x_range = x_max - x_min
        y_range = y_max - y_min

        index = min(usable_w / max(x_range, 1), usable_h / max(y_range, 1))
        px = round(pad + (hub.x - x_min) * index +
                   (usable_w - x_range * index) / 2)
        py = round(pad + (y_max - hub.y) * index +
                   (usable_h - y_range * index) / 2)

        v_drones: list[Drone] = []
        for id in drones:
            if id.path[0] in hubs:
                v_drones.append(id)

        return cls(hub.name, px, py, hub.color, v_drones)


class DroneForVisual:
    """Represent a drone placed in the pygame window.

    Attributes:
        id (str): Drone identifier.
        dx (int): Horizontal pixel position.
        dy (int): Vertical pixel position.
    """

    def __init__(self, id: str, dx: int, dy: int):
        """Store the pixel position of a drone.

        Args:
            id (str): Drone identifier.
            dx (int): Horizontal pixel position.
            dy (int): Vertical pixel position.
        """
        self.id = id
        self.dx = dx
        self.dy = dy

    @classmethod
    def to_pixel(cls, turn_state: dict[str, tuple[str, str]],
                 drone: Drone, pygame_hubs: list[HubForVisual]
                 ) -> 'DroneForVisual':
        """Place a drone on its hub, or halfway along its link.

        Args:
            turn_state (dict[str, tuple[str, str]]): Position of each drone.
                The tuple is (hub, "") on a hub, or (hub_a, hub_b) in transit.
            drone (Drone): Drone to place.
            pygame_hubs (list[HubForVisual]): Hubs with pixel positions.

        Returns:
            DroneForVisual: The drone with its pixel position.
        """
        if turn_state[drone.id][1] and pygame_hubs:
            for hub in pygame_hubs:
                if hub.name and turn_state[drone.id][0] == hub.name:
                    pa_x = hub.px
                    pa_y = hub.py
                if turn_state[drone.id][1] == hub.name:
                    pb_x = hub.px
                    pb_y = hub.py
            id_x = round((pb_x + pa_x) / 2)
            id_y = round((pb_y + pa_y) / 2)
        elif not turn_state[drone.id][1] and pygame_hubs:
            for hub in pygame_hubs:
                if hub.name and turn_state[drone.id][0] == hub.name:
                    id_x = hub.px
                    id_y = hub.py

        return cls(drone.id, id_x, id_y)


class VisualTools:
    """Build the per-turn drone states and draw the simulation."""

    @staticmethod
    def turn_shot(drone_gps: list[list[str]],
                  drones: list[Drone]
                  ) -> list[dict[str, tuple[str, str]]]:
        """Record the position of every drone after each turn.

        A drone missing from a turn keeps its previous position.

        Args:
            drone_gps (list[list[str]]): Moves of each turn. Each move is
                "id-hub" or "id-hub_a-hub_b".
            drones (list[Drone]): Drones, used for the initial position.

        Returns:
            list[dict[str, tuple[str, str]]]: One dictionary per turn. The
                tuple is (hub, "") or (hub_a, hub_b).
        """
        current: dict[str, tuple[str, str]] = {}
        for vehicule in drones:
            current[vehicule.id] = vehicule.path[0], ''

        states: list[dict[str, tuple[str, str]]] = []

        for turn in drone_gps:
            for entry in turn:
                parts = entry.split('-')
                drone = parts[0]

                if len(parts) == 2:
                    current[drone] = parts[1], ''
                elif len(parts) == 3:
                    current[drone] = parts[1], parts[2]

            states.append(current.copy())

        return states

    @staticmethod
    def draw_map(map: Map, pygame_hubs: list[HubForVisual],
                 shots: list[dict[str, tuple[str, str]]],
                 drones: list[Drone]) -> None:
        """Open a window and animate the drones along their turns.

        Each turn stays on screen for 30 frames. The window closes when
        the user quits it.

        Args:
            map (Map): Map whose connections are drawn.
            pygame_hubs (list[HubForVisual]): Hubs with pixel positions.
            shots (list[dict[str, tuple[str, str]]]): Drone positions for
                each turn, as returned by turn_shot.
            drones (list[Drone]): Drones to draw.

        Returns:
            None: The function returns when the window is closed.
        """
        connections = map.connections

        pygame.init()
        width = 1400
        heigth = 600

        window = pygame.display.set_mode((width, heigth))
        pygame.display.set_caption("FLY_IN")

        hubs_by_name = {hub.name: hub for hub in pygame_hubs}
        clock = pygame.time.Clock()
        turn = 0
        frames = 0
        turn_frame = 30

        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

            window.fill("white")

            for link in connections:
                hub_a = hubs_by_name.get(link.a.name)
                hub_b = hubs_by_name.get(link.b.name)
                if hub_a is None or hub_b is None:
                    continue
                pygame.draw.line(
                    window, 'grey',
                    [hub_a.px, hub_a.py],
                    [hub_b.px, hub_b.py],
                    3)

            for hub in pygame_hubs:
                pygame.draw.circle(
                    window, hub.color,
                    [hub.px, hub.py], 10, 0)

            progress = min(frames / turn_frame, 1)
            previous = shots[max(turn - 1, 0)]
            state = shots[turn]
            places: dict[tuple[int, int], int] = {}
            for drone in drones:
                origin = DroneForVisual.to_pixel(previous, drone, pygame_hubs)
                visual = DroneForVisual.to_pixel(state, drone, pygame_hubs)
                x = round(origin.dx + (visual.dx - origin.dx) * progress)
                y = round(origin.dy + (visual.dy - origin.dy) * progress)
                key = visual.dx, visual.dy
                rank = places.get(key, 0)
                places[key] = rank + 1
                pygame.draw.circle(
                    window, 'black',
                    [x, y], 5)

            pygame.display.update()
            clock.tick(30)
            frames += 1
            if frames >= turn_frame and turn < len(shots) - 1:
                turn += 1
                frames = 0
