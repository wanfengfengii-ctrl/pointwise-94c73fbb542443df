from .exposure import dose


def inspect(cabinet, coupon, numbers):
    wanted = set(numbers)
    found = {}
    total = 0
    with cabinet.snapshot() as point:
        for row in point.rows():
            total += dose((row,), coupon)
            if row[0] in wanted:
                found[row[0]] = row
    return total, found
