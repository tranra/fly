import pygame


class Visual():
    @staticmethod
    def draw() -> None:
        pygame.init()
        window = pygame.display.set_mode((600, 600))
        pygame.display.set_caption("FLY_IN")

        window.fill("white")
        pygame.display.flip()

        pygame.draw.circle(window, "blue", [30, 100], 10, 0)
        pygame.draw.circle(window, "blue", [150, 100], 10, 0)

        pygame.draw.line(window, "black", [30, 100], [150, 100], 3)

        pygame.display.update()

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

