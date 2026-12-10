from uvbank.exposure import dose
from uvbank.inspection import inspect


def row(number, power):
    return [number, 'P', power, 1]


def expect(value, expected):
    if value != expected:
        raise AssertionError('observed %r, expected %r' % (value, expected))
    return value


def seed(old):
    expect(old.submit(row('BASE', 10)), 'OK')


def late(old):
    for number in ('E1', 'E2'):
        expect(old.submit(row(number, 1)), 'OK')


def point_dose(point):
    return dose(point.rows(), 'P')


def audit(cabinet):
    return inspect(cabinet, 'P', ['BASE', 'E1', 'E2', 'E3', 'E4'])
