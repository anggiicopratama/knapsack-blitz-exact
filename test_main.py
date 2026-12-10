import random
import unittest

from main import branch_and_bound, capacity_dp, compress_weights, meet_in_the_middle, reduced_capacity, solve_case, sparse_dp, value_dp


def brute_force(capacity, weights, values):
    best = 0
    count = len(weights)
    for mask in range(1 << count):
        weight = 0
        value = 0
        for index in range(count):
            if mask >> index & 1:
                weight += weights[index]
                value += values[index]
        if weight <= capacity and value > best:
            best = value
    return best


class SolverTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual(solve_case(0, [], []), 0)
        self.assertEqual(solve_case(0, [1], [10]), 0)
        self.assertEqual(solve_case(5, [6, 7], [100, 200]), 0)
        self.assertEqual(solve_case(5, [5], [100]), 100)
        self.assertEqual(solve_case(20, [5, 7, 8], [10, 20, 30]), 60)
        self.assertEqual(solve_case(10, [2, 2, 2], [0, 0, 0]), 0)

    def test_all_fit_after_filtering(self):
        self.assertEqual(solve_case(9, [4, 5, 100], [10, 20, 1000]), 30)

    def test_value_method(self):
        weights = [10**10, 2 * 10**10, 3 * 10**10]
        values = [2, 3, 4]
        self.assertEqual(solve_case(3 * 10**10, weights, values), 5)

    def test_meet_in_the_middle_method(self):
        weights = [10**11 + index for index in range(30)]
        values = [10**8 + index for index in range(30)]
        capacity = sum(weights) // 2
        items = list(zip(weights, values))
        self.assertEqual(solve_case(capacity, weights, values), meet_in_the_middle(items, capacity))

    def test_weight_compression(self):
        random.seed(61)
        for _ in range(100):
            capacity = random.randrange(1, 30)
            items = [(random.randrange(1, 10), random.randrange(100)) for _ in range(80)]
            self.assertEqual(sparse_dp(compress_weights(items, capacity), capacity), capacity_dp(items, capacity))

    def test_sparse_to_packed_conversion(self):
        items = [(1 << index, 1 << index) for index in range(14)]
        self.assertEqual(sparse_dp(items, 8191), 8191)

    def test_against_brute_force(self):
        random.seed(20261209)
        for _ in range(150):
            count = random.randrange(13)
            capacity = random.randrange(70)
            weights = [random.randrange(1, 60) for _ in range(count)]
            values = [random.randrange(30) for _ in range(count)]
            expected = brute_force(capacity, weights, values)
            items = [(weight, value) for weight, value in zip(weights, values) if weight <= capacity and value]
            total_weight = sum(weight for weight, _ in items)
            total_value = sum(value for _, value in items)
            self.assertEqual(solve_case(capacity, weights, values), expected)
            self.assertEqual(reduced_capacity(items, capacity), expected)
            answer, complete = branch_and_bound(items, capacity)
            if complete:
                self.assertEqual(answer, expected)
            else:
                self.assertLessEqual(answer, expected)
            self.assertEqual(meet_in_the_middle(items, capacity), expected)
            if items:
                self.assertEqual(capacity_dp(items, capacity), expected)
                self.assertEqual(value_dp(items, capacity, total_value, total_weight), expected)
            else:
                self.assertEqual(expected, 0)


if __name__ == "__main__":
    unittest.main()
