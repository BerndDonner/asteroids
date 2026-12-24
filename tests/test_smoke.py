"""Run the actual game loop without a display or audio device."""

import os
import unittest
from unittest.mock import Mock, patch

import pygame

import main as game
from constants import SCREEN_HEIGHT, SCREEN_WIDTH


class GameSmokeTest(unittest.TestCase):
    def test_headless_game_loop(self):
        frames = 12
        clock = Mock()
        clock.tick.return_value = 100  # Simulate 100 ms per frame.
        events = [[] for _ in range(frames)]
        events.append([pygame.event.Event(pygame.QUIT)])

        with patch.dict(
            os.environ, {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}
        ):
            try:
                with (
                    patch.object(pygame.time, "Clock", return_value=clock),
                    patch.object(pygame.event, "get", side_effect=events) as poll,
                    patch.object(
                        pygame.display, "flip", wraps=pygame.display.flip
                    ) as flip,
                ):
                    game.main()

                self.assertEqual(poll.call_count, frames + 1)
                self.assertEqual(flip.call_count, frames)
                self.assertEqual(clock.tick.call_count, frames)
                self.assertEqual(pygame.display.get_driver(), "dummy")
                self.assertEqual(
                    pygame.display.get_surface().get_size(),
                    (SCREEN_WIDTH, SCREEN_HEIGHT),
                )
                # The simulated elapsed time exceeds ASTEROID_SPAWN_RATE.
                self.assertGreater(len(game.Asteroid.containers[0]), 0)
            finally:
                pygame.quit()


if __name__ == "__main__":
    unittest.main()
