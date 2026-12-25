#!/usr/bin/env python3
"""Clean-room arithmetic for the 16-bit-int / 16-bit-size_t table path.

This models only unsigned C arithmetic and table entry extents. It executes no
upstream code and requires no packages or network access.
"""

MODULUS = 1 << 16
BACKENDS = (("9x58", 144), ("21x25", 136))


def wrapped_allocation(window, entry_size):
    return ((1 << (window - 2)) * entry_size) % MODULUS


def main():
    for window in range(2, 17):
        for name, entry_size in BACKENDS:
            entries = 1 << (window - 2)
            required = entries * entry_size
            allocated = wrapped_allocation(window, entry_size)
            wraps = required >= MODULUS
            first_bad = allocated // entry_size if wraps else None
            print(
                f"w={window:2d} {name:5s} entries={entries:5d} "
                f"required={required:7d} allocated16={allocated:5d} "
                f"wraps={str(wraps):5s} first_bad={first_bad}"
            )
            if not wraps:
                assert allocated == required
            else:
                assert first_bad < entries
                assert allocated - first_bad * entry_size < entry_size
                over = required - allocated
                assert over > 0

    for name, entry_size, expected_allocated, expected_first in (
        ("9x58", 144, 32768, 227),
        ("21x25", 136, 16384, 120),
    ):
        entries = 2048
        required = entries * entry_size
        allocated = wrapped_allocation(13, entry_size)
        first_bad = allocated // entry_size
        assert allocated == expected_allocated
        assert first_bad == expected_first
        assert required - allocated == 262144
        final_end = entries * entry_size
        print(
            f"DEFAULT {name}: allocated={allocated}, first_bad={first_bad}, "
            f"first_bad_span=[{first_bad * entry_size},{(first_bad + 1) * entry_size - 1}], "
            f"final_entry_end={final_end}, addressed_beyond={required - allocated}"
        )

    for entry_size in (144, 136):
        assert wrapped_allocation(10, entry_size) == 256 * entry_size
        assert wrapped_allocation(11, entry_size) != 512 * entry_size
        assert (1 << (24 - 2)) * entry_size in (
            603979776,
            570425344,
        )

    print("All arithmetic assertions passed.")


if __name__ == "__main__":
    main()
