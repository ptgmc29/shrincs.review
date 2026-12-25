"""Clean-room model of BIP 360 tree-depth handling: bounded traversal vs unbounded walk."""

MAX_DEPTH = 128


def make_left_chain(depth: int):
    node = {"leaf": True}
    for _ in range(depth):
        node = [node, {"leaf": True}]
    return node


def make_right_chain(depth: int):
    node = {"leaf": True}
    for _ in range(depth):
        node = [{"leaf": True}, node]
    return node


def bounded_root_depth_check(tree, depth: int = 0) -> int:
    """Models compute_merkle_root depth guard: raises ValueError when branch depth >= 128."""
    if isinstance(tree, dict):
        return 1
    if depth >= MAX_DEPTH:
        raise ValueError(f"leaf deeper than {MAX_DEPTH}")
    if not (isinstance(tree, list) and len(tree) == 2):
        raise ValueError("expected binary branch")
    return bounded_root_depth_check(tree[0], depth + 1) + bounded_root_depth_check(
        tree[1], depth + 1
    )


def unbounded_path_walk(tree, path: int = 0, depth: int = 0):
    """Models walk_script_tree_paths: tracks depth for bit shift (1 << depth) with no MAX_DEPTH guard."""
    if isinstance(tree, dict):
        return [path]
    assert isinstance(tree, list) and len(tree) == 2
    return unbounded_path_walk(tree[0], path, depth + 1) + unbounded_path_walk(
        tree[1], path | (1 << depth), depth + 1
    )


def main() -> None:
    for label, builder, d in [
        ("left-chain-128", make_left_chain, 128),
        ("left-chain-129", make_left_chain, 129),
        ("right-chain-129", make_right_chain, 129),
        ("left-chain-1000", make_left_chain, 1000),
    ]:
        t = builder(d)
        try:
            n = bounded_root_depth_check(t)
            root_res = f"ACCEPTED(leaves={n})"
        except ValueError as e:
            root_res = f"ValueError({e})"
        try:
            paths = unbounded_path_walk(t)
            max_bits = max(p.bit_length() for p in paths)
            walk_res = f"ACCEPTED(count={len(paths)}, max_bit_length={max_bits}, max_path=0x{max(paths):x})"
        except Exception as e:
            walk_res = f"{type(e).__name__}({e})"
        print(f"{label}: bounded_root={root_res} | unbounded_walk={walk_res}")


if __name__ == "__main__":
    main()
