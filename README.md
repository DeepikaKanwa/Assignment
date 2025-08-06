# Smart Discount Allocation Engine

## Overview
This solution implements a smart discount allocation system that distributes a fixed discount kitty among sales agents based on multiple performance attributes. The allocation considers:
- Performance score
- Seniority (in months)
- Target achievement percentage
- Number of active clients

The system normalizes these attributes, calculates a composite score using configurable weights, and allocates discounts proportionally. It includes support for min/max constraints per agent and generates human-readable justifications for each allocation.

## Key Features
- **Data-driven allocation**: Uses normalized agent attributes
- **Configurable weights**: Adjust importance of different factors
- **Min/Max constraints**: Ensures fair distribution limits
- **Justification generation**: Explains allocation decisions
- **Edge case handling**: Zero kitty, no agents, equal scores, etc.
- **Unit tests**: Comprehensive test coverage

## How It Works
1. **Normalization**: Scales agent attributes to 0-1 range
2. **Composite Scoring**: Calculates weighted sum of attributes
3. **Proportional Allocation**: Distributes kitty based on scores
4. **Constraint Application**: Enforces min/max limits
5. **Justification**: Generates human-readable explanations

## Run Instructions
1. **Install dependencies**:
   ```bash
   # No external dependencies required
   
2. **Run allocation**:
    ```bash
    python discount_allocator.py input.json

3. **Run tests**:
    Run test_discount_allocator.py to validate the following cases:
    ✅ Normal input with variation in scores
    ✅ All agents with same scores
    ✅ Rounding edge case with non-divisible kitty
    ```bash
     python -m unittest test_discount_allocator

## Input Format:
      ```bash
        {
          "siteKitty": 10000,
          "salesAgents": [
            {
              "id": "A1",
              "performanceScore": 90,
              "seniorityMonths": 18,
              "targetAchievedPercent": 85,
              "activeClients": 12
            },
            {
              "id": "A2",
              "performanceScore": 70,
              "seniorityMonths": 6,
              "targetAchievedPercent": 60,
              "activeClients": 8
            }
          ]
        }

## Output Format:
   ```bash
    {
  "allocations": [
    {
      "id": "A1",
      "assignedDiscount": 6000,
      "justification": "Consistently high performance, long-term contribution, strong sales effectiveness, handles large client portfolio"
    },
    {
      "id": "A2",
      "assignedDiscount": 4000,
      "justification": "Moderate performance, new joiner"
    }
  ]
}