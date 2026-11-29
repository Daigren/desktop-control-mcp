import unittest
from pydantic import ValidationError
from desktop_mcp.core.models import Rect
from desktop_mcp.safety import check_point


class GeometryTests(unittest.TestCase):
    def test_monitor_edges(self):
        monitor = Rect(left=-100, top=10, width=100, height=60)
        check_point([monitor], -100, 10)
        with self.assertRaises(ValueError):
            check_point([monitor], 0, 10)

    def test_invalid_size(self):
        with self.assertRaises(ValidationError):
            Rect(left=0, top=0, width=0, height=5)