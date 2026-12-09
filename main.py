import os
from bisect import bisect_right


def capacity_dp(items, capacity):
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = dp[room - weight] + value
            if candidate > dp[room]:
                dp[room] = candidate
    return dp[capacity]


def sparse_dp(items, capacity):
    ordered = sorted(items, reverse=True)
    states = [(0, 0)]
    for index, (weight, value) in enumerate(ordered):
        limit = capacity - weight
        states += [(old_weight + weight, old_value + value) for old_weight, old_value in states if old_weight <= limit]
        states.sort()
        pruned = []
        best = -1
        for old_weight, old_value in states:
            if old_value > best:
                pruned.append((old_weight, old_value))
                best = old_value
        states = pruned
        if len(states) > 4096:
            dp = [0] * (capacity + 1)
            for old_weight, old_value in states:
                dp[old_weight] = old_value
            best = 0
            for room in range(capacity + 1):
                if dp[room] > best:
                    best = dp[room]
                else:
                    dp[room] = best
            for weight, value in ordered[index + 1:]:
                for room in range(capacity, weight - 1, -1):
                    candidate = dp[room - weight] + value
                    if candidate > dp[room]:
                        dp[room] = candidate
            return dp[capacity]
    return states[-1][1]


def value_dp(items, capacity, total_value, total_weight):
    unreachable = total_weight + 1
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    reachable = 0
    for weight, value in sorted(items, key=lambda item: item[1]):
        for previous_score in range(reachable, -1, -1):
            previous = dp[previous_score]
            if previous != unreachable:
                candidate = previous + weight
                target = previous_score + value
                if candidate < dp[target]:
                    dp[target] = candidate
        reachable += value
    for score in range(total_value, -1, -1):
        if dp[score] <= capacity:
            return score
    return 0


def pareto(items):
    items.sort()
    result = []
    best = -1
    for weight, value in items:
        if value > best:
            result.append((weight, value))
            best = value
    return result


def meet_in_the_middle(items, capacity):
    middle = len(items) // 2
    left = [(0, 0)]
    for weight, value in items[:middle]:
        left += [(old_weight + weight, old_value + value) for old_weight, old_value in left]
    right = [(0, 0)]
    for weight, value in items[middle:]:
        right += [(old_weight + weight, old_value + value) for old_weight, old_value in right]
    right = pareto(right)
    right_weights = [weight for weight, _ in right]
    best = 0
    for weight, value in left:
        index = bisect_right(right_weights, capacity - weight) - 1
        if index >= 0:
            candidate = value + right[index][1]
            if candidate > best:
                best = candidate
    return best


def solve_case(capacity, weights, values):
    if not weights or capacity == 0:
        return 0
    total_weight = sum(weights)
    total_value = sum(values)
    if total_weight <= capacity:
        return total_value

    items = [(weight, value) for weight, value in zip(weights, values) if weight <= capacity and value]
    if not items:
        return 0
    if len(items) == 1:
        return items[0][1]

    total_weight = sum(weight for weight, _ in items)
    total_value = sum(value for _, value in items)
    if total_weight <= capacity:
        return total_value

    count = len(items)
    capacity_cost = count * capacity
    value_cost = count * total_value
    if capacity_cost <= value_cost and capacity_cost <= 2_000_000:
        if count <= 500 and (capacity <= 4000 or count <= 100):
            return sparse_dp(items, capacity)
        return capacity_dp(items, capacity)
    if value_cost <= 2_000_000:
        return value_dp(items, capacity, total_value, total_weight)
    return meet_in_the_middle(items, capacity)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    input_name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    with open(os.path.join(input_dir, input_name), "rb") as source:
        numbers = list(map(int, source.read().split()))

    answers = []
    position = 0
    test_count = numbers[position]
    position += 1
    for _ in range(test_count):
        count = numbers[position]
        capacity = numbers[position + 1]
        position += 2
        weights = numbers[position:position + 2 * count:2]
        values = numbers[position + 1:position + 2 * count:2]
        position += 2 * count
        answers.append(str(solve_case(capacity, weights, values)))

    output_name = input_name[:-3] + ".out"
    with open(os.path.join(output_dir, output_name), "w") as target:
        target.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
