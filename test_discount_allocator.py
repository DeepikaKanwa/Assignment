import unittest
from discount_allocator import DiscountAllocator


class TestDiscountAllocator(unittest.TestCase):
    def setUp(self):
        self.agents = [
            {"id": "A1", "performanceScore": 90, "seniorityMonths": 18,
             "targetAchievedPercent": 85, "activeClients": 12},
            {"id": "A2", "performanceScore": 70, "seniorityMonths": 6,
             "targetAchievedPercent": 60, "activeClients": 8},
            {"id": "A3", "performanceScore": 85, "seniorityMonths": 12,
             "targetAchievedPercent": 75, "activeClients": 10}
        ]

    def test_normal_case(self):
        allocator = DiscountAllocator(10000, self.agents)
        result = allocator.run_allocation()

        # Verify total allocation
        total = sum(a['assignedDiscount'] for a in result['allocations'])
        self.assertAlmostEqual(total, 10000, places=2)

        # Verify allocations are proportional
        allocations = {a['id']: a['assignedDiscount'] for a in result['allocations']}
        self.assertGreater(allocations['A1'], allocations['A3'])
        self.assertGreater(allocations['A3'], allocations['A2'])

        # Verify justifications exist
        for a in result['allocations']:
            self.assertTrue(a['justification'])

    def test_all_same_scores(self):
        agents = [
            {"id": "B1", "performanceScore": 80, "seniorityMonths": 12,
             "targetAchievedPercent": 75, "activeClients": 10},
            {"id": "B2", "performanceScore": 80, "seniorityMonths": 12,
             "targetAchievedPercent": 75, "activeClients": 10}
        ]

        allocator = DiscountAllocator(10000, agents)
        result = allocator.run_allocation()

        # Both should get equal allocation
        allocations = result['allocations']
        self.assertAlmostEqual(allocations[0]['assignedDiscount'], 5000, places=1)
        self.assertAlmostEqual(allocations[1]['assignedDiscount'], 5000, places=1)

        # Justifications should indicate equal distribution
        self.assertIn("equal distribution", allocations[0]['justification'].lower())
        self.assertIn("identical evaluation scores", allocations[0]['justification'].lower())

    def test_min_max_constraints(self):
        allocator = DiscountAllocator(
            site_kitty=10000,
            sales_agents=self.agents,
            min_discount=1500,
            max_discount=5000
        )

        result = allocator.run_allocation()
        allocations = result['allocations']

        # Verify constraints are respected
        for a in allocations:
            self.assertGreaterEqual(a['assignedDiscount'], 1500)
            self.assertLessEqual(a['assignedDiscount'], 5000)

        # Verify total allocation
        total = sum(a['assignedDiscount'] for a in allocations)
        self.assertAlmostEqual(total, 10000, places=2)

    def test_zero_kitty(self):
        allocator = DiscountAllocator(0, self.agents)
        result = allocator.run_allocation()

        for a in result['allocations']:
            self.assertEqual(a['assignedDiscount'], 0)

    def test_no_agents(self):
        allocator = DiscountAllocator(10000, [])
        result = allocator.run_allocation()
        self.assertEqual(result['allocations'], [])

    def test_rounding_edge_case(self):
        agents = [
            {"id": "C1", "performanceScore": 1, "seniorityMonths": 1,
             "targetAchievedPercent": 1, "activeClients": 1},
            {"id": "C2", "performanceScore": 99, "seniorityMonths": 99,
             "targetAchievedPercent": 99, "activeClients": 99}
        ]

        allocator = DiscountAllocator(1000, agents)
        result = allocator.run_allocation()
        total = sum(a['assignedDiscount'] for a in result['allocations'])
        self.assertAlmostEqual(total, 1000, places=2)


if __name__ == "__main__":
    unittest.main()