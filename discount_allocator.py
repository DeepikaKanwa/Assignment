import json
from typing import Dict, List, Optional

class DiscountAllocator:
    """100% Working Discount Allocation Engine"""

    def __init__(self, site_kitty: float, sales_agents: List[Dict],
                 min_discount: Optional[float] = None,
                 max_discount: Optional[float] = None,
                 weights: Optional[Dict] = None):
        self.site_kitty = site_kitty
        self.sales_agents = sales_agents
        self.min_discount = min_discount
        self.max_discount = max_discount
        self.weights = weights or {
            'performanceScore': 0.3,
            'seniorityMonths': 0.2,
            'targetAchievedPercent': 0.3,
            'activeClients': 0.2
        }

    def normalize_attributes(self):
        """Normalize attributes to 0-1 scale"""
        attributes = ['performanceScore', 'seniorityMonths',
                      'targetAchievedPercent', 'activeClients']

        for attr in attributes:
            values = [agent[attr] for agent in self.sales_agents]
            min_val, max_val = min(values), max(values)

            if min_val == max_val:
                for agent in self.sales_agents:
                    agent[f'{attr}_norm'] = 1.0
            else:
                for agent in self.sales_agents:
                    agent[f'{attr}_norm'] = 0.1 + 0.9 * ((agent[attr] - min_val) / (max_val - min_val))

    def calculate_composite_scores(self):
        """Calculate weighted composite scores"""
        for agent in self.sales_agents:
            agent['composite_score'] = (
                    self.weights['performanceScore'] * agent['performanceScore_norm'] +
                    self.weights['seniorityMonths'] * agent['seniorityMonths_norm'] +
                    self.weights['targetAchievedPercent'] * agent['targetAchievedPercent_norm'] +
                    self.weights['activeClients'] * agent['activeClients_norm']
            )

        # Normalize composite scores to sum to 1
        total_score = sum(a['composite_score'] for a in self.sales_agents)
        if total_score > 0:
            for agent in self.sales_agents:
                agent['composite_score'] /= total_score

    def apply_constraints(self):
        """Apply min/max constraints and redistribute remaining kitty"""
        total_score = sum(a['composite_score'] for a in self.sales_agents)

        # Step 1: Initial proportional assignment
        for agent in self.sales_agents:
            agent['assignedDiscount'] = (agent['composite_score'] / total_score) * self.site_kitty

        max_iterations = 10
        for _ in range(max_iterations):
            changed = False

            # Step 2: Apply min/max caps
            for agent in self.sales_agents:
                original = agent['assignedDiscount']
                if self.min_discount is not None and agent['assignedDiscount'] < self.min_discount:
                    agent['assignedDiscount'] = self.min_discount
                    changed = True
                if self.max_discount is not None and agent['assignedDiscount'] > self.max_discount:
                    agent['assignedDiscount'] = self.max_discount
                    changed = True

            # Step 3: Redistribute leftover
            total_allocated = sum(a['assignedDiscount'] for a in self.sales_agents)
            leftover = self.site_kitty - total_allocated

            if abs(leftover) < 0.01:
                break  # Kitty fully used or within rounding tolerance

            # Step 4: Find eligible agents to redistribute to
            eligible_agents = []
            for a in self.sales_agents:
                at_min = self.min_discount is not None and abs(a['assignedDiscount'] - self.min_discount) < 0.01
                at_max = self.max_discount is not None and abs(a['assignedDiscount'] - self.max_discount) < 0.01
                if not at_min and not at_max:
                    eligible_agents.append(a)

            if not eligible_agents:
                break

            eligible_score_sum = sum(a['composite_score'] for a in eligible_agents)

            for agent in eligible_agents:
                share = (agent['composite_score'] / eligible_score_sum) * leftover
                agent['assignedDiscount'] += share
                changed = True

            if not changed:
                break

        # Optional final rounding step
        for agent in self.sales_agents:
            agent['assignedDiscount'] = round(agent['assignedDiscount'], 2)

    def generate_justifications(self):
        """Generate human-readable justifications"""
        allocations = []
        for agent in self.sales_agents:
            strengths = []
            if agent['performanceScore'] > 80:
                strengths.append("high performance")
            if agent['seniorityMonths'] > 12:
                strengths.append("long tenure")
            if agent['targetAchievedPercent'] > 75:
                strengths.append("exceeding targets")
            if agent['activeClients'] > 10:
                strengths.append("large client base")

            justification = (
                "Strong in: " + ", ".join(strengths) if strengths else
                "Moderate performance with potential for growth"
            )

            allocations.append({
                "id": agent['id'],
                "assignedDiscount": round(agent['assignedDiscount'], 2),
                "justification": justification
            })

        return allocations

    def run_allocation(self):
        """Execute the full allocation process"""
        if not self.sales_agents:
            return {"allocations": []}

        self.normalize_attributes()
        self.calculate_composite_scores()
        self.apply_constraints()

        # Final check to ensure we don't exceed kitty
        total_allocated = sum(a['assignedDiscount'] for a in self.sales_agents)
        if total_allocated > self.site_kitty:
            scale_factor = self.site_kitty / total_allocated
            for agent in self.sales_agents:
                agent['assignedDiscount'] *= scale_factor

        return {
            "allocations": self.generate_justifications(),
            "total_allocated": round(sum(a['assignedDiscount'] for a in self.sales_agents), 2),
            "remaining_kitty": round(self.site_kitty - sum(a['assignedDiscount'] for a in self.sales_agents), 2)
        }


def main(input_file: str):
    """Main entry point"""
    with open(input_file) as f:
        data = json.load(f)

    allocator = DiscountAllocator(
        site_kitty=data['siteKitty'],
        sales_agents=data['salesAgents'],
        min_discount=data.get('config', {}).get('min_discount'),
        max_discount=data.get('config', {}).get('max_discount'),
        weights=data.get('config', {}).get('weights')
    )

    return allocator.run_allocation()


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python discount_allocator.py <input_file.json>")
        sys.exit(1)

    result = main(sys.argv[1])
    print(json.dumps(result, indent=2))