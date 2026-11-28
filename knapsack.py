def zero_one_knapsack(parcels, capacity):
    if not isinstance(capacity, int) or capacity < 0:
        raise ValueError("Capacity must be a non-negative integer.")

    for parcel in parcels:
        if not isinstance(parcel["weight"], int) or parcel["weight"] < 0:
            raise ValueError("Parcel weights must be non-negative integers.")

        if parcel["value"] < 0:
            raise ValueError("Parcel values cannot be negative.")

    n = len(parcels)

    # dp[i][w] = maximum value using first i parcels
    # with capacity w.
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        parcel = parcels[i - 1]
        weight = parcel["weight"]
        value = parcel["value"]

        for w in range(capacity + 1):
            # Do not select this parcel.
            dp[i][w] = dp[i - 1][w]

            # Select this parcel if it fits.
            if weight <= w:
                selected_value = value + dp[i - 1][w - weight]
                dp[i][w] = max(dp[i][w], selected_value)

    # Reconstruct selected parcels.
    selected = []
    remaining_capacity = capacity

    for i in range(n, 0, -1):
        if dp[i][remaining_capacity] != dp[i - 1][remaining_capacity]:
            parcel = parcels[i - 1]
            selected.append(parcel)
            remaining_capacity -= parcel["weight"]

    selected.reverse()

    total_weight = sum(p["weight"] for p in selected)
    total_value = sum(p["value"] for p in selected)

    return {
        "selected_parcels": selected,
        "total_weight": total_weight,
        "total_value": total_value,
        "unused_capacity": capacity - total_weight,
        "time_complexity": "O(n * capacity)",
        "space_complexity": "O(n * capacity)"
    }
