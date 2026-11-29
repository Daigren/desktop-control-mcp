import unittest
from unittest.mock import Mock, patch
from desktop_mcp.adapters.input import Input
from desktop_mcp.core.models import Rect


class InputTests(unittest.TestCase):
    def setUp(self):
        self.adapter = Input(Mock(monitors=lambda: [Rect(left=0, top=0, width=20, height=20)]))

    @patch("desktop_mcp.adapters.input.pg.click")
    def test_click(self, click):
        self.adapter.click(3, 4, "left", 2, .1)
        click.assert_called_once_with(3, 4, clicks=2, interval=.1, button="left")

    @patch("desktop_mcp.adapters.input.pg.click")
    def test_partial_coordinate(self, click):
        with self.assertRaises(ValueError):
            self.adapter.click(3, None, "right", 1, 0)
        click.assert_not_called()