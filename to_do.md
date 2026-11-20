"don’t rebuildeverything, but take time to explore how the tools you’re using actually work"

## List of possible exceptions:

## Program testing:
- for unit test: `pytest` or `unittest`

## virtual environment:
- `conda` ?

## OOP review:
- what makes a program an OOP?

## Let drones fly:
- `nb_drones`: number of drones

**Zone definition** (coordinate: int | unique start | unique end)
- `start_hub: name x y [metadata]`
- `end_hub: name x y [metadata]`
- `hub: name x y [metadata]`
- metadata? [zone=type color=value max_drones=number]

**Zone type**
- `normal`: default (1 turn movement cost)
- `blocked`: inaccessible
- `restricted`:dangerous (2 turns)
- `priority`:preferred

**Colors**
- valid single_word strings: `red`, `blue`

**Connections**
- `connection: name1-name2 [metadata]`
- edge: bidirectional connection between 2 zones
- metadata: [max_link_capacity=number] (default: 1)

## Mandatory part:
Goal: move drones from start to end using the fewest possible simulation turns (moves)

### Pathfinding and algorithm Requirements:
- move: depends on link capacity and hub max_drone
- choice: zone type, path length (x, y),

### Zone Occupancy Rules
- max_drones
- max_link_capacity

### Movement and Turn Mechanics
Rules:
- hub capacity: if `current_drone` < `max_drone` => allow drone to move in (one by one) else `close` hub; `current_drone` add or remove according to the movement (in or out) inside the hub. if hub is `full` => strategic waiting.
current_drone = drone_in_hub + new_commer

- link capacity: if `linked_drone` < `max_link_capacity` => allow drone to enter the connection link. if `destination` is `restricted`: drone stay `in_transit` and arrive in the `destination` in the next turn.

if destination.max_drone < path.max_link_capacity:
    if destination.zone == 'restricted':
        for d in range(destination.max_drone):
            go in the link
    else:
        for d in range(destination.max_drone):
            go to the destination hub
else:
    if destination.zone == 'restricted':
        for d in range(path.max_link_capacity):
            go in the link
    else:
        for d in range(path.max_link_capacity):
            go to the destination hub

- freed space in the same turn:

- start.max_drone = end.max_drone = nb_drones

function play_turn(drones, map):

    # ---- 1. SNAPSHOT: everything is derived from drone positions ----
    occupancy = {hub: 0 for every hub}     # drones sitting in the hub
    reserved  = {hub: 0 for every hub}     # drones in transit toward the hub
    link_use  = {link: 0 for every link}   # drones that start crossing it THIS turn
    line      = []                         # movements to print

    for drone in drones that are not delivered:
        if drone.in_transit:
            reserved[drone.target] += 1
        else:
            occupancy[drone.hub] += 1

    # ---- 2. FORCED MOVES: arrivals (no choice, no waiting) ----
    for drone in drones that are in_transit:
        reserved[drone.target]  -= 1
        occupancy[drone.target] += 1        # the slot was booked at departure
        drone.hub = drone.target
        drone.in_transit = False
        line.append(drone.name + "-" + drone.hub)

    # ---- 3. VOLUNTARY MOVES: closest to the goal first ----
    waiting = drones that are not in transit and not delivered
    sort waiting by (remaining distance to goal, drone number)

    for drone in waiting:
        A = drone.hub
        B = next hub after A on the drone's path
        L = the link between A and B

        # free space RIGHT NOW (not the maximum)
        if B is start or B is end:
            free_hub = infinity
        else:
            free_hub = B.max_drones - occupancy[B] - reserved[B]
        free_link = L.max_link_capacity - link_use[L]

        if free_hub > 0 and free_link > 0 and B is not blocked:
            occupancy[A] -= 1               # frees a slot for later drones this turn
            link_use[L]  += 1

            if B.zone == "restricted":
                drone.in_transit = True
                drone.target = B
                reserved[B] += 1            # slot booked NOW, since it cannot wait
                line.append(drone.name + "-" + name_of(L))
            else:
                occupancy[B] += 1
                drone.hub = B
                line.append(drone.name + "-" + B.name)
                if B is end:
                    drone.delivered = True  # no longer tracked
        # else: the drone waits; nothing changes

    print the line (idle drones are not listed)

### Parser Constraints




<!-- {'connection': 'start-maze_a1 [max_link_capacity=2]'} -->
<!-- {'connection': 'maze_a1-maze_a2'} -->
<!-- {'connection': 'maze_a1-maze_b1'} -->
<!-- {'connection': 'maze_b1-maze_b2'} -->
<!-- {'connection': 'maze_b2-maze_c2'} -->
<!-- {'connection': 'maze_c2-maze_a2'} -->
<!-- {'connection': 'maze_c2-bottleneck'} -->
<!-- {'connection': 'start-dead_end1 [max_link_capacity=2]'} -->
<!-- {'connection': 'dead_end1-dead_end2'} -->
<!-- {'connection': 'maze_a2-dead_end3'} -->
<!-- {'connection': 'maze_a2-trap_loop1'} -->
<!-- {'connection': 'trap_loop1-trap_loop2'} -->
<!-- {'connection': 'trap_loop2-maze_c1'} -->
<!-- {'connection': 'maze_b1-maze_c1'} -->
<!-- {'connection': 'maze_c1-maze_b2'} -->
<!-- {'connection': 'maze_b2-maze_a2'} -->
<!-- {'connection': 'bottleneck-final_stretch1'} -->
<!-- {'connection': 'bottleneck-final_stretch2'} -->
<!-- {'connection': 'bottleneck-final_stretch3'} -->
<!-- {'connection': 'final_stretch1-goal'} -->
<!-- {'connection': 'final_stretch2-goal'} -->
<!-- {'connection': 'final_stretch3-goal'} -->


<!-- start-maze_a1 -->
<!-- maze_a1-maze_a2 -->
<!-- maze_a1-maze_b1 -->
<!-- maze_b1-maze_b2 -->
<!-- maze_b2-maze_c2 -->
<!-- maze_c2-maze_a2 -->
<!-- maze_c2-bottleneck -->
<!-- start-dead_end1 -->
<!-- dead_end1-dead_end2 -->
<!-- maze_a2-dead_end3 -->
<!-- maze_a2-trap_loop1 -->
<!-- trap_loop1-trap_loop2 -->
<!-- trap_loop2-maze_c1 -->
<!-- maze_b1-maze_c1 -->
<!-- maze_c1-maze_b2 -->
<!-- maze_b2-maze_a2 -->
<!-- bottleneck-final_stretch1 -->
<!-- bottleneck-final_stretch2 -->
<!-- bottleneck-final_stretch3 -->
<!-- final_stretch1-goal -->
<!-- final_stretch2-goal -->
<!-- final_stretch3-goal -->
