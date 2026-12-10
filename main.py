import os
from bisect import bisect_right


def compare_ratio(left, right):
    left_product = left[1] * right[0]
    right_product = right[1] * left[0]
    if left_product < right_product:
        return 1
    if left_product > right_product:
        return -1
    return 0


def ratio_order(items):
    ordered = sorted(items, key=lambda item: item[1] / item[0], reverse=True)
    index = 0
    while index < len(ordered):
        ratio = ordered[index][1] / ordered[index][0]
        end = index + 1
        while end < len(ordered) and ordered[end][1] / ordered[end][0] == ratio:
            end += 1
        for position in range(index + 1, end):
            item = ordered[position]
            cursor = position - 1
            while cursor >= index and compare_ratio(item, ordered[cursor]) < 0:
                ordered[cursor + 1] = ordered[cursor]
                cursor -= 1
            ordered[cursor + 1] = item
        index = end
    return ordered


def branch_and_bound(items, capacity, node_limit=1000):
    ordered = ratio_order(items)
    count = len(ordered)
    best = 0
    room = capacity
    for weight, score in ordered:
        if weight <= room:
            room -= weight
            best += score

    prefix_weights = [0]
    prefix_values = [0]
    for weight, value in ordered:
        prefix_weights.append(prefix_weights[-1] + weight)
        prefix_values.append(prefix_values[-1] + value)

    def bound(index, room):
        full = bisect_right(prefix_weights, prefix_weights[index] + room) - 1
        total = prefix_values[full] - prefix_values[index]
        if full == count:
            return total
        remaining = room - (prefix_weights[full] - prefix_weights[index])
        weight, value = ordered[full]
        return total + value * remaining // weight

    nodes = 0

    def search(index, room, value):
        nonlocal best, nodes
        nodes += 1
        if nodes > node_limit:
            raise OverflowError
        if value > best:
            best = value
        if index == count or value + bound(index, room) <= best:
            return
        weight, score = ordered[index]
        if weight <= room:
            search(index + 1, room - weight, value + score)
        search(index + 1, room, value)

    try:
        search(0, capacity, 0)
        return best, True
    except OverflowError:
        return best, False


def compress_weights(items, capacity):
    groups = {}
    for weight, value in items:
        groups.setdefault(weight, []).append(value)
    result = []
    for weight, values in groups.items():
        limit = capacity // weight
        if len(values) > limit:
            values = sorted(values, reverse=True)[:limit]
        result.extend((weight, value) for value in values)
    return result


def capacity_dp(items, capacity):
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for room in range(capacity, weight - 1, -1):
            candidate = dp[room - weight] + value
            if candidate > dp[room]:
                dp[room] = candidate
    return dp[capacity]


def packed_setup(capacity, total_value):
    bits = (total_value.bit_length() + 8) // 8 * 8
    lanes = capacity + 1
    lane = (1).to_bytes(bits // 8, "little")
    ones = int.from_bytes(lane * lanes, "little")
    return bits, lanes, ones, (1 << (lanes * bits)) - 1, ones << (bits - 1), (1 << bits) - 1


def pack_states(states, capacity, bits):
    lanes = capacity + 1
    width = bits // 8
    buffer = bytearray(lanes * width)
    previous_weight = 0
    previous_value = 0
    for weight, value in states:
        if weight > previous_weight:
            buffer[previous_weight * width:weight * width] = previous_value.to_bytes(width, "little") * (weight - previous_weight)
        previous_weight = weight
        previous_value = value
    buffer[previous_weight * width:] = previous_value.to_bytes(width, "little") * (lanes - previous_weight)
    return int.from_bytes(buffer, "little")


def packed_continue(packed, remaining, capacity, total_value, setup=None):
    bits, lanes, ones, all_bits, high_bits, lane_mask = setup or packed_setup(capacity, total_value)
    not_high = all_bits ^ high_bits
    for weight, value in remaining:
        high_ones = ones & ~((1 << (weight * bits)) - 1)
        candidate = ((packed << (weight * bits)) + value * high_ones) & all_bits
        selection = ((packed | high_bits) - (candidate & not_high)) & high_bits
        selection = (selection >> (bits - 1)) * lane_mask
        packed = candidate ^ ((packed ^ candidate) & selection)
    return (packed >> (capacity * bits)) & lane_mask


def reduced_capacity(items, capacity):
    ordered = ratio_order(items)
    prefix_weights = [0]
    prefix_values = [0]
    best = 0
    room = capacity
    for weight, value in ordered:
        if weight <= room:
            room -= weight
            best += value
        prefix_weights.append(prefix_weights[-1] + weight)
        prefix_values.append(prefix_values[-1] + value)
    break_index = bisect_right(prefix_weights, capacity) - 1
    if break_index == len(ordered):
        return best
    break_weight, break_value = ordered[break_index]
    residual = capacity - prefix_weights[break_index]
    bound_numerator = prefix_values[break_index] * break_weight + break_value * residual
    if best == bound_numerator // break_weight:
        return best
    bound_limit = (best + 1) * break_weight
    base_weight = 0
    base_value = 0
    core = []
    for index, (weight, value) in enumerate(ordered):
        if index < break_index:
            reduced_cost = value * break_weight - break_value * weight
            if bound_numerator - reduced_cost < bound_limit:
                base_weight += weight
                base_value += value
            else:
                core.append((weight, value))
        elif index > break_index:
            reduced_cost = break_value * weight - value * break_weight
            if bound_numerator - reduced_cost >= bound_limit:
                core.append((weight, value))
        else:
            core.append((weight, value))
    if not core:
        return best
    answer = packed_continue(0, core, capacity - base_weight, sum(value for _, value in core))
    return max(best, base_value + answer)


def sparse_dp(items, capacity, total_value=None):
    if total_value is None:
        total_value = sum(value for _, value in items)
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
        if len(states) > 64:
            setup = packed_setup(capacity, total_value)
            packed = pack_states(states, capacity, setup[0])
            return packed_continue(packed, ordered[index + 1:], capacity, total_value, setup)
    return states[-1][1]


def value_dp(items, capacity, total_value, total_weight):
    bits = ((2 * total_weight + 1).bit_length() + 8) // 8 * 8
    lanes = total_value + 1
    lane = (1).to_bytes(bits // 8, "little")
    ones = int.from_bytes(lane * lanes, "little")
    all_bits = (1 << (lanes * bits)) - 1
    high_bits = ones << (bits - 1)
    not_high = all_bits ^ high_bits
    lane_mask = (1 << bits) - 1
    unreachable = total_weight + 1
    packed = unreachable * (ones ^ 1)
    for weight, value in items:
        low_mask = (1 << (value * bits)) - 1
        low_ones = ones & low_mask
        high_ones = ones & ~low_mask
        candidate = ((packed << (value * bits)) + weight * high_ones + unreachable * low_ones) & all_bits
        selection = ((packed | high_bits) - (candidate & not_high)) & high_bits
        selection = (selection >> (bits - 1)) * lane_mask
        packed = packed ^ ((packed ^ candidate) & selection)
    width = bits // 8
    raw = packed.to_bytes(lanes * width, "little")
    for score in range(total_value, -1, -1):
        weight = int.from_bytes(raw[score * width:(score + 1) * width], "little")
        if weight <= capacity:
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
    if count <= 120 and min(capacity_cost, value_cost) > 20000:
        if capacity_cost <= 2_000_000:
            return reduced_capacity(items, capacity)
        if value_cost > 2_000_000:
            answer, complete = branch_and_bound(items, capacity)
            if complete:
                return answer
    if capacity_cost <= value_cost and capacity_cost <= 2_000_000:
        if count <= 500:
            return sparse_dp(items, capacity, total_value)
        if count > 2 * capacity:
            compressed = compress_weights(items, capacity)
            if len(compressed) <= 500:
                return sparse_dp(compressed, capacity)
            return capacity_dp(compressed, capacity)
        return capacity_dp(items, capacity)
    if value_cost <= 2_000_000:
        return value_dp(items, capacity, total_value, total_weight)
    return meet_in_the_middle(items, capacity)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    input_name = next(name for name in os.listdir(input_dir) if name.endswith(".in"))
    input_path = os.path.join(input_dir, input_name)
    descriptor = os.open(input_path, os.O_RDONLY)
    input_data = os.read(descriptor, os.fstat(descriptor).st_size)
    os.close(descriptor)
    numbers = list(map(int, input_data.split()))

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
    output_data = ("\n".join(answers) + "\n").encode()
    descriptor = os.open(os.path.join(output_dir, output_name), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    position = 0
    while position < len(output_data):
        position += os.write(descriptor, output_data[position:])
    os.close(descriptor)
    os._exit(0)


if __name__ == "__main__":
    main()
