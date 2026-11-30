import unittest

from sorting import merge_sort_parcels, quick_sort_parcels
from knapsack import zero_one_knapsack
from graph import build_graph
from dijkstra import dijkstra, shortest_path
from tsp import nearest_neighbor_tsp


class TestCourierAlgorithms(unittest.TestCase):

    def setUp(self):
        self.parcels = [
            {"id": "P1", "priority": 2, "value": 300, "weight": 3},
            {"id": "P2", "priority": 5, "value": 900, "weight": 8},
            {"id": "P3", "priority": 4, "value": 700, "weight": 6},
            {"id": "P4", "priority": 5, "value": 600, "weight": 4}
        ]

    def test_merge_sort(self):
        result, comparisons = merge_sort_parcels(self.parcels)

        self.assertEqual(
            [p["id"] for p in result],
            ["P2", "P4", "P3", "P1"]
        )
        self.assertGreaterEqual(comparisons, 0)

    def test_quick_sort(self):
        result, comparisons = quick_sort_parcels(self.parcels)

        self.assertEqual(
            [p["id"] for p in result],
            ["P2", "P4", "P3", "P1"]
        )
        self.assertGreaterEqual(comparisons, 0)

    def test_knapsack(self):
        result = zero_one_knapsack(self.parcels, 12)

        self.assertEqual(result["total_weight"], 12)
        self.assertEqual(result["total_value"], 1500)

    def test_graph_and_dijkstra(self):
        locations = ["HUB", "A", "B", "C"]

        roads = [
            ("HUB", "A", 4),
            ("HUB", "B", 10),
            ("A", "B", 2),
            ("A", "C", 8),
            ("B", "C", 3)
        ]

        graph = build_graph(locations, roads)

        distances, _ = dijkstra(graph, "HUB")

        self.assertEqual(distances["A"], 4)
        self.assertEqual(distances["B"], 6)
        self.assertEqual(distances["C"], 9)

    def test_shortest_path(self):
        graph = build_graph(
            ["HUB", "A", "B"],
            [
                ("HUB", "A", 4),
                ("A", "B", 2),
                ("HUB", "B", 10)
            ]
        )

        result = shortest_path(graph, "HUB", "B")

        self.assertEqual(result["distance"], 6)
        self.assertEqual(result["path"], ["HUB", "A", "B"])

    def test_tsp(self):
        matrix = {
            "HUB": {"HUB": 0, "A": 4, "B": 7},
            "A": {"HUB": 4, "A": 0, "B": 2},
            "B": {"HUB": 7, "A": 2, "B": 0}
        }

        result = nearest_neighbor_tsp(matrix, "HUB")

        self.assertEqual(result["route"], ["HUB", "A", "B", "HUB"])
        self.assertEqual(result["total_distance"], 13)


if __name__ == "__main__":
    unittest.main()
