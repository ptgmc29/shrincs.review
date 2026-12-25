#!/usr/bin/env python3
"""Clean-room count check for FND-164061 (no upstream code compiled or run).

Counts, as a function of the Tap multi_a key count n, the number of witness
elements returned by the Tr::get_satisfaction path and the initial stack the
node sees after removing the leaf script and control block.
"""
for n in (999, 1000, 1001, 1002, 1003):
    sat_stack = n                    # one item per key, k signatures and n-k empty pushes
    tr_witness_items = sat_stack + 2 # + leaf script + control block (best_tap_spend L949-955)
    node_initial_stack = tr_witness_items - 2
    print(f"n={n} satisfaction_stack={sat_stack} "
          f"Tr_get_satisfaction_items={tr_witness_items} "
          f"node_initial_stack={node_initial_stack} "
          f"node_reject_stack_size={node_initial_stack > 1000} "
          f"tap_check_witness_reject={sat_stack > 1000}")
