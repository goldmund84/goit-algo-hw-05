from typing import Iterable, Optional


def binary_search(sorted_array: Iterable[float], target: float) -> tuple[int, Optional[float]]:
    """
    Виконує двійковий пошук у відсортованому масиві та повертає:
    - кількість ітерацій пошуку;
    - верхню межу (найменше значення у масиві, що >= target).
    """
    array = list(sorted_array)
    if not array:
        return 0, None

    left, right = 0, len(array) - 1
    iterations = 0
    upper_bound: Optional[float] = None

    while left <= right:
        iterations += 1
        mid = (left + right) // 2
        mid_value = array[mid]

        if mid_value >= target and (upper_bound is None or mid_value < upper_bound):
            upper_bound = mid_value

        if mid_value < target:
            left = mid + 1
        else:
            right = mid - 1

    if upper_bound is None and left < len(array):
        upper_bound = array[left]

    return iterations, upper_bound


if __name__ == "__main__":
    dataset = [-7.5, -3.2, 0.0, 0.25, 1.1, 2.8, 5.5, 7.3, 9.9]

    for value in [-10, -3.2, 0.3, 6.2, 10]:
        iters, upper = binary_search(dataset, value)
        print(f"value={value:>5}: iterations={iters}, upper_bound={upper}")
