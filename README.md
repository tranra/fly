*This project has been created as part of the 42 curriculum by anratsim.*

# Fly-in

## Description

Fly-in routes a fleet of drones from a start zone to an end zone. The zones and the links between them come from a text file. Several drones can move during the same turn, but a zone and a link can only hold a limited number of drones. The goal is to deliver every drone in as few turns as possible.

A normal or priority zone costs one turn to enter. A restricted zone costs two turns: the drone enters the link on one turn and arrives on the next turn. A blocked zone cannot be entered. The start zone and the end zone can hold every drone.

```text
start ---- waypoint1 ---- waypoint2 ---- goal
```

On this path the link accepts one drone at a time, so the drones leave `start` one after another.

## Instructions

Python 3.10 or later is required.

```bash
make install
make run MAP=maps/easy/01_linear_path.txt
```

`MAP` is required. A path ending in `.txt` opens that file. A directory name, such as `MAP=maps/easy`, lists its contents with numbers and asks again until a `.txt` file is chosen. Without `MAP`, the program stops with `Missing path.`

The program prints one line of movements per turn, then the total number of turns, and opens a window with the network. Close the window to leave the program.

```bash
make test          # run unittest on the maps
make debug         # run under pdb
make lint          # flake8 and mypy
make lint-strict   # flake8 and mypy --strict
make clean         # remove caches
```

Map files live in `maps/`. Comments start with `#` and are ignored. A hub line looks like this:

```text
hub: waypoint1 1 0 [color=blue]
connection: start-waypoint1
```

`zone` defaults to `normal`, `max_drones` defaults to 1, and `max_link_capacity` defaults to 1. Tags inside the brackets can appear in any order.

## Algorithm

Every drone starts with the same path. That path is a Dijkstra search from the start hub to the end hub. Entering a hub costs 1 turn, or 2 turns when the hub is restricted. When two paths cost the same number of turns, the path that crosses more priority zones is kept. Blocked zones are never used. No graph library is used: the search walks the neighbor lists built from the connections.

During one turn the program does three things:

1. Drones already on a restricted link arrive. A drone on that link cannot wait there.
2. Drones that can still move are ordered by the number of hubs left on their path.
3. Each drone enters the next hub when both the hub and the link have a free place. A drone that leaves a hub frees that place for another drone in the same turn. If the next hub is full, the drone looks for another path. The new path is accepted only when it costs at most one extra turn. Otherwise the drone waits.

The chosen path is kept until a hub is full, so on a narrow link the drones follow each other. The simulation stops when every drone has reached the end zone. A drone that does not move is left off that turn's line. A move into a normal, priority, or end zone is printed as `D0-zone`. A move onto a restricted link is printed as `D0-hubA-hubB`.

The search runs once, then each turn only checks the next hub. That keeps the memory to the path of each drone plus the occupancy of the hubs and links.

## Visual representation

After the text output, a pygame window draws the map. Grey lines are the links. Each hub is a circle in the color given by the file. Black circles are the drones.

A drone slides along the link of the current turn for about one second, then the next turn begins. The window stays on the last position until it is closed. Waiting, forks, and restricted links are visible there, which the text lines do not show.

## Example

Input from `maps/easy/01_linear_path.txt`:

```text
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

Output:

```text
D0-waypoint1
D0-waypoint2 D1-waypoint1
D0-goal D1-waypoint2
D1-goal

Number of turns:4
```

The link accepts one drone, so `D1` moves one turn after `D0`. Both drones are delivered in 4 turns. The target for this map is 6 turns or fewer.

## Resources

- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [PEP 257 docstrings](https://peps.python.org/pep-0257/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [pygame documentation](https://www.pygame.org/docs/)

AI was used as a help to understand runtime errors, to compare the simulation with the subject rules, and to review the routing, the parser, and the pygame drawing. Every explanation was checked against the code before it was kept.
