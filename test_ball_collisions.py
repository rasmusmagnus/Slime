import unittest

import numpy as np

from renderables import Ball, Player


class BallCollisionTests(unittest.TestCase):
    def setUp(self):
        self.ball = Ball()
        self.player = Player(True)
        self.player.center[:] = (100, 150)
        self.ball.center[:] = (100, 100)

    def test_collision_preserves_impact_speed_with_restitution(self):
        self.ball.velocity[:] = (0, 4)

        self.ball.bounce_off_player(self.player)

        self.assertAlmostEqual(self.ball.velocity[1], -3.6)
        self.assertAlmostEqual(np.linalg.norm(self.ball.velocity), 3.6)
        self.assertGreater(
            np.linalg.norm(self.ball.center - self.player.center),
            self.ball.radius + self.player.height,
        )

    def test_collision_inherits_slime_movement(self):
        self.ball.velocity[:] = (0, 4)
        self.player.velocity[:] = (4, 0)

        self.ball.bounce_off_player(self.player)

        self.assertAlmostEqual(self.ball.velocity[0], 0.8)
        self.assertAlmostEqual(self.ball.velocity[1], -3.6)

    def test_separating_overlap_is_corrected_without_another_bounce(self):
        self.ball.velocity[:] = (0, -4)

        self.ball.bounce_off_player(self.player)
        velocity_after_first_contact = self.ball.velocity.copy()
        self.ball.bounce_off_player(self.player)

        np.testing.assert_array_equal(self.ball.velocity, velocity_after_first_contact)


if __name__ == "__main__":
    unittest.main()
