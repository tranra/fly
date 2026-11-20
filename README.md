Keys: nb_drones, start_hub, hub, end_hub, connection

```
class Hub():
    def __init__(self, name:str, x: int, y: int, color: str|None, zone: str|None, max_drone: int|None):
        ...

class Connection():
    def __init__(self, a: Hub, b: Hub):
        ...

class Map():
    def __init__(self, nb_drones: int, hubs: dict[str, Hub], connections: list[Connection], start: str, end: str):
        ...

def neighbors(links: list[Connection]) -> dict[str, list[str]]:
    ...
```
