#!/usr/bin/env python3
"""Clean-room arithmetic checks for signet unknown-versionbit warning windows.

This models only the state transitions and integer formulas read from the pinned
C++ source. It does not import or execute upstream code.
"""

TIMESPAN = 14 * 24 * 60 * 60
BIP9_PERIOD = 2016
BIP9_THRESHOLD = 1815
SIGNAL_SPAN = 2 * BIP9_PERIOD  # STARTED plus LOCKED_IN, with full signalling


def warning_params(spacing):
    period = TIMESPAN // spacing
    return period, period * 3 // 4


def first_warning_count(spacing):
    """Return the actual-deployment and warning-window facts for one alignment.

    The hypothetical unknown deployment starts at A, the first 2016-block
    boundary at or after D. Miners signal for its STARTED and LOCKED_IN periods
    and stop at ACTIVE. The warning's first STARTED-period count covers [D, 2D).
    """
    period, threshold = warning_params(spacing)
    start = ((period + BIP9_PERIOD - 1) // BIP9_PERIOD) * BIP9_PERIOD
    signal_end = start + SIGNAL_SPAN
    overlap = max(0, min(signal_end, 2 * period) - max(start, period))
    fits = start >= period and signal_end <= 2 * period
    locks = overlap >= threshold
    return period, threshold, start, signal_end, overlap, fits, locks


def deployment_state(height, start):
    if height < start:
        return "DEFINED"
    if height < start + BIP9_PERIOD:
        return "STARTED"
    if height < start + SIGNAL_SPAN:
        return "LOCKED_IN"
    return "ACTIVE"


def warning_states(spacing, start, last_period=4):
    """Replay warning transitions for block D, 2D, ..., last_period*D."""
    period, threshold = warning_params(spacing)
    signal_end = start + SIGNAL_SPAN

    def signals(height):
        # The pre-upgrade node has no known deployment setting this bit.
        return start <= height < signal_end

    state = "STARTED"  # The DEFINED -> STARTED transition is for block D.
    states = {period: state}
    for multiple in range(2, last_period + 1):
        boundary = multiple * period
        if state == "STARTED":
            count = sum(signals(h) for h in range(boundary - period, boundary))
            state = "LOCKED_IN" if count >= threshold else "STARTED"
        elif state == "LOCKED_IN":
            state = "ACTIVE"
        states[boundary] = state
    return states


def main():
    accepted = [s for s in range(1, TIMESPAN + 1) if TIMESPAN % s == 0]
    assert len(accepted) == 216

    print("accepted block-time divisors:", len(accepted))
    for spacing in (150, 224, 225):
        d, w, start, active, count, fits, locks = first_warning_count(spacing)
        print(
            f"S={spacing}: D={d}, W={w}, actual STARTED={start}, "
            f"actual ACTIVE={active}, first warning count={count}, "
            f"full span fits={fits}, warning LOCKED_IN at 2D={locks}"
        )
        assert fits
        assert count == SIGNAL_SPAN
        assert locks is (spacing >= 225)
        states = warning_states(spacing, start)
        assert deployment_state(active - 1, start) == "LOCKED_IN"
        assert deployment_state(active, start) == "ACTIVE"
        if spacing <= 224:
            assert states[2 * d] == states[3 * d] == states[4 * d] == "STARTED"
        else:
            assert states[2 * d] == "LOCKED_IN"
            assert states[3 * d] == states[4 * d] == "ACTIVE"
        print("  warning states:", states)

    # Every accepted S <= 224 has the same full-span missed-warning construction.
    for spacing in (s for s in accepted if s <= 224):
        *_, count, fits, locks = first_warning_count(spacing)
        assert fits and count == SIGNAL_SPAN and not locks
    d224, w224 = warning_params(224)
    d225, w225 = warning_params(225)
    assert (d224, w224) == (5400, 4050)
    assert (d225, w225) == (5376, 4032)
    print("all accepted S <= 224: full 4032-block signal span is below warning threshold")
    print("S=225 control: exactly 4032 signals meet the warning threshold")

    # For S > 600, W < 1512 < 1815. Signal exactly W blocks in the warning's
    # first count window and nowhere else. No 2016-block deployment window can
    # reach 1815, but the warning still moves LOCKED_IN at 2D and ACTIVE at 3D.
    for spacing in (s for s in accepted if s > 600):
        d, w = warning_params(spacing)
        assert d < BIP9_PERIOD and w < 1512
        actual_max_in_any_2016_window = w
        assert actual_max_in_any_2016_window < BIP9_THRESHOLD
    for spacing in (600, 1200, 604800, 1209600):
        d, w = warning_params(spacing)
        print(
            f"S={spacing}: D={d}, W={w}; exactly W total signals yields "
            f"warning LOCKED_IN for block {2*d} and ACTIVE for block {3*d}, "
            f"while actual BIP9 lock-in is impossible"
        )
    assert warning_params(1209600) == (1, 0)
    zero_states = warning_states(1209600, 2016)
    assert zero_states[2] == "LOCKED_IN" and zero_states[3] == "ACTIVE"
    print("S=1209600 zero-signal states:", zero_states)
    print("S=1209600: zero signals satisfy count >= threshold (0 >= 0) for every monitored bit")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
