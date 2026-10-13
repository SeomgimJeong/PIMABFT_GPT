"""Apply a per-child address-space limit, then exec without a shell."""
import os
import resource
import sys


def main():
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        raise SystemExit("usage: process_guard.py MEMORY_MIB -- EXECUTABLE [ARGS ...]")
    limit = int(sys.argv[1]) * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.execv(sys.argv[3], sys.argv[3:])


if __name__ == "__main__":
    main()
