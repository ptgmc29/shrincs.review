#!/usr/bin/env python3
"""Clean-room reproduction and matched controls for FND-107571.

Models Mbed-TLS/TF-PSA-Crypto (commit 146811368f4f4bc754964def303b5775ab5eed42):
- drivers/builtin/src/bignum_core.c:294-331 (mbedtls_mpi_core_write_be)
- drivers/builtin/src/psa_crypto_ecp.c:703-734 (mbedtls_psa_ecp_generate_key_iop_complete)
- drivers/builtin/src/ecp.c:3118-3148 (mbedtls_ecp_write_key_ext, control)

Verifies that passing key_output_size = 66 + delta (delta >= 1) to
mbedtls_psa_ecp_generate_key_iop_complete returns PSA_SUCCESS with *key_len = 66,
yet right-aligns the P-521 private scalar d across key_output_size bytes:
- key_output[0..65] holds floor(d / 2^(8*delta)) (or 0 when delta >= 66)
- key_output[66..66+delta-1] receives secret low bytes of d past *key_len.
"""

PSA_SUCCESS = 0
PSA_ERROR_BUFFER_TOO_SMALL = -138
MBEDTLS_ERR_MPI_BUFFER_TOO_SMALL = -0x0006

# NIST P-521 group order n (FIPS 186-5 / SP 800-186)
P521_N = (
    0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
)
P521_NBITS = 521
P521_KEY_BYTES = (P521_NBITS + 7) // 8  # PSA_BITS_TO_BYTES(521) == 66


def int_to_limbs(val: int, cil: int) -> list[int]:
    """Convert non-negative integer to little-endian limbs of cil bytes."""
    nlimbs = (P521_KEY_BYTES + cil - 1) // cil
    mask = (1 << (8 * cil)) - 1
    return [(val >> (8 * cil * i)) & mask for i in range(nlimbs)]


def get_byte(limbs: list[int], cil: int, idx: int) -> int:
    """Equivalent to GET_BYTE(X, i) in bignum_core.c."""
    limb_idx = idx // cil
    byte_in_limb = idx % cil
    return (limbs[limb_idx] >> (8 * byte_in_limb)) & 0xFF


def mbedtls_mpi_core_write_be(
    limbs: list[int], cil: int, buf: bytearray, output_length: int
) -> int:
    """Line-for-line model of drivers/builtin/src/bignum_core.c:294-331."""
    stored_bytes = len(limbs) * cil
    if stored_bytes < output_length:
        bytes_to_copy = stored_bytes
        p_offset = output_length - stored_bytes
        for i in range(output_length - stored_bytes):
            buf[i] = 0
    else:
        bytes_to_copy = output_length
        p_offset = 0
        for i in range(bytes_to_copy, stored_bytes):
            if get_byte(limbs, cil, i) != 0:
                return MBEDTLS_ERR_MPI_BUFFER_TOO_SMALL

    for i in range(bytes_to_copy):
        buf[p_offset + bytes_to_copy - i - 1] = get_byte(limbs, cil, i)
    return 0


def mbedtls_psa_ecp_generate_key_iop_complete(
    d: int, cil: int, key_output: bytearray, key_output_size: int
) -> tuple[int, int]:
    """Model of drivers/builtin/src/psa_crypto_ecp.c:703-734."""
    key_len = P521_KEY_BYTES
    if key_len > key_output_size:
        return PSA_ERROR_BUFFER_TOO_SMALL, key_len
    limbs = int_to_limbs(d, cil)
    rc = mbedtls_mpi_core_write_be(limbs, cil, key_output, key_output_size)
    return rc, key_len


def mbedtls_ecp_write_key_ext(
    d: int, cil: int, buf: bytearray, buflen: int
) -> tuple[int, int]:
    """Matched control: drivers/builtin/src/ecp.c:3118-3148."""
    olen = P521_KEY_BYTES
    if olen > buflen:
        return PSA_ERROR_BUFFER_TOO_SMALL, 0
    limbs = int_to_limbs(d, cil)
    # Passes olen (66), NOT buflen.
    rc = mbedtls_mpi_core_write_be(limbs, cil, buf, olen)
    return rc, olen


def main() -> None:
    # Deterministic full-entropy 521-bit P-521 private scalar in [1, n-1]
    d = int.from_bytes(
        bytes([0x01] + [(0xA0 + i) & 0xFF for i in range(1, P521_KEY_BYTES)]),
        "big",
    )
    assert 1 <= d < P521_N
    expected_be = d.to_bytes(P521_KEY_BYTES, "big")

    for cil in (8, 4):  # 64-bit (stored_bytes=72) and 32-bit (stored_bytes=68)
        arch = f"{cil * 8}-bit (ciL={cil}, stored_bytes={len(int_to_limbs(d, cil)) * cil})"
        print(f"=== Architecture: {arch} ===")

        # Control 1: exact-size buffer (delta = 0, key_output_size = 66)
        buf0 = bytearray(b"\xAA" * P521_KEY_BYTES)
        st, klen = mbedtls_psa_ecp_generate_key_iop_complete(d, cil, buf0, P521_KEY_BYTES)
        assert st == PSA_SUCCESS and klen == 66 and bytes(buf0) == expected_be
        print("  [CONTROL PASS] iop_complete(size=66, delta=0): exact 66-byte key match")

        # Control 2: mbedtls_ecp_write_key_ext with oversized buffer (size=132, delta=66)
        buf_ctrl = bytearray(b"\xAA" * 132)
        st, olen = mbedtls_ecp_write_key_ext(d, cil, buf_ctrl, 132)
        assert st == PSA_SUCCESS and olen == 66
        assert bytes(buf_ctrl[:66]) == expected_be
        assert bytes(buf_ctrl[66:]) == b"\xAA" * 66
        print("  [CONTROL PASS] mbedtls_ecp_write_key_ext(size=132, delta=66): "
              "buf[0..65]==d, tail untouched")

        # Defect cases: delta in {1, 4, 8, 32, 65, 66, 67}
        # Note: on 64-bit, size=67,70 exercise stored_bytes >= output_length;
        # size=74,98,131,132,133 exercise stored_bytes < output_length.
        for delta in (1, 4, 8, 32, 65, 66, 67):
            size = P521_KEY_BYTES + delta
            buf = bytearray(b"\xAA" * size)
            st, klen = mbedtls_psa_ecp_generate_key_iop_complete(d, cil, buf, size)
            assert st == PSA_SUCCESS and klen == 66

            caller_view = bytes(buf[:klen])
            caller_scalar = int.from_bytes(caller_view, "big")
            expected_trunc = d >> (8 * delta)
            assert caller_scalar == expected_trunc

            past_len = bytes(buf[klen:])
            tail_secret_start = max(0, delta - P521_KEY_BYTES)
            expected_tail = (
                b"\x00" * tail_secret_start
                + expected_be[P521_KEY_BYTES - min(delta, P521_KEY_BYTES) :]
            )
            assert past_len == expected_tail
            assert past_len != b"\xAA" * delta

            # Verify core/psa_crypto.c:8655 tail-slice workaround recovers d
            tail_slice = bytes(buf[size - klen : size])
            assert tail_slice == expected_be

            print(
                f"  [DEFECT] size={size:3d} (delta={delta:2d}): status=PSA_SUCCESS, "
                f"*key_len={klen}, key_output[0..65]==d>>{8*delta:3d} "
                f"(leading_zeros={min(delta, 66):2d}, lost_bits={min(521, 8*delta):3d}), "
                f"secret_bytes_past_key_len={min(delta, 66):2d}"
            )

    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
