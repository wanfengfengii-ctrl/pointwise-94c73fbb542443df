def validate(row):
    if len(row) != 4:
        raise ValueError('four exposure fields required')
    number, coupon, power, seconds = row
    if not all(isinstance(x, str) and x for x in (number, coupon)):
        raise ValueError('empty identifier')
    if not all(type(x) is int and x >= 0 for x in (power, seconds)):
        raise ValueError('invalid exposure')
    return tuple(row)


def dose(rows, coupon):
    return sum(power * seconds for _, name, power, seconds in rows if name == coupon)
