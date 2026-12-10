import subprocess
import sys


def main():
    commands = [['-m', 'unittest', '-v', 'tests.test_shift']]
    commands.extend(['-m', 'bench.demo', case] for case in ('handover', 'delta', 'half', 'reopen', 'load'))
    results = []
    for args in commands:
        code = subprocess.run([sys.executable, *args], check=False).returncode
        results.append(code)
        print('exit=%d %s' % (code, ' '.join(args)), flush=True)
    return int(any(results))


if __name__ == '__main__':
    raise SystemExit(main())
