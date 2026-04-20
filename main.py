import asyncio
import pygame

from controller import GameController


async def main():
    pygame.init()
    pygame.font.init()
    try:
        controller = GameController()
        await controller.run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
