def _comes_first(a, b):
    """Return True if parcel a should appear before parcel b."""
    if a["priority"] != b["priority"]:
        return a["priority"] > b["priority"]

    if a["value"] != b["value"]:
        return a["value"] > b["value"]

    return str(a["id"]) < str(b["id"])


def merge_sort_parcels(parcels):
    comparisons = 0

    def sort(arr):
        nonlocal comparisons

        if len(arr) <= 1:
            return arr

        mid = len(arr) // 2
        left = sort(arr[:mid])
        right = sort(arr[mid:])

        result = []
        i = j = 0

        while i < len(left) and j < len(right):
            comparisons += 1

            if _comes_first(left[i], right[j]):
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])
        return result

    result = sort(parcels[:])
    return result, comparisons


def quick_sort_parcels(parcels):
    arr = parcels[:]
    comparisons = 0

    def partition(low, high):
        nonlocal comparisons

        pivot = arr[high]
        i = low - 1

        for j in range(low, high):
            comparisons += 1

            if _comes_first(arr[j], pivot):
                i += 1
                arr[i], arr[j] = arr[j], arr[i]

        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        return i + 1

    def sort(low, high):
        if low < high:
            pivot_index = partition(low, high)
            sort(low, pivot_index - 1)
            sort(pivot_index + 1, high)

    sort(0, len(arr) - 1)
    return arr, comparisons
