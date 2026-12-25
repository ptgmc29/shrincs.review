#include <cstdio>
#include <cstddef>
#include <cstdint>
#include "src/crypto/shrincs.h"

namespace shrincs_cpp_mirror {
using namespace shrincs;
// Include exact constexpr declarations copied verbatim from pinned src/crypto/shrincs.cpp lines 22-56:
constexpr size_t N{16};

constexpr unsigned WOTS_CHAIN_BITS{4};
constexpr unsigned WOTS_CHAIN_MAX{(1U << WOTS_CHAIN_BITS) - 1};

// Stateless component (an SLH-DSA variant).
constexpr unsigned SPHX_LAYER_COUNT{5};
constexpr unsigned SPHX_XMSS_HEIGHT{9};
constexpr unsigned SPHX_FORS_HEIGHT{13};
constexpr unsigned SPHX_FORS_COUNT{10};
constexpr unsigned WOTS_TW_CHAIN_COUNT1{32};
constexpr unsigned WOTS_TW_CHAIN_COUNT2{3};
constexpr unsigned WOTS_TW_CHAIN_COUNT{WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2};
constexpr unsigned WOTS_TW_CHECKSUM_MAX{WOTS_TW_CHAIN_COUNT1 * WOTS_CHAIN_MAX};
constexpr size_t WOTS_TW_CHAINS_SIZE{WOTS_TW_CHAIN_COUNT * N};
constexpr size_t SPHX_XMSS_SIGNATURE_SIZE{WOTS_TW_CHAINS_SIZE + N * SPHX_XMSS_HEIGHT};
constexpr size_t HYPERTREE_SIGNATURE_SIZE{SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE};
constexpr size_t FORS_DIGEST_SIZE{(SPHX_FORS_COUNT * SPHX_FORS_HEIGHT + 7) / 8};
constexpr size_t FORS_SIGNATURE_SIZE{N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)};
constexpr unsigned SPHX_TREE_INDEX_BITS{SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)};
constexpr size_t SPHX_DIGEST_TREE_INDEX_SIZE{(SPHX_TREE_INDEX_BITS + 7) / 8};
constexpr size_t SPHX_DIGEST_LEAF_INDEX_SIZE{(SPHX_XMSS_HEIGHT + 7) / 8};
constexpr size_t SPHX_SIGNATURE_SIZE{N + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE};

// Stateful component (FXMSS over WOTS+C).
constexpr unsigned FXMSS_HEIGHT{255};
constexpr unsigned FXMSS_INDEX_BITS{64};
constexpr unsigned WOTS_C_CHAIN_COUNT{32};
constexpr unsigned WOTS_C_CONSTANT_SUM{240};
constexpr size_t WOTS_C_CHAINS_SIZE{WOTS_C_CHAIN_COUNT * N};

static_assert(1 + SPHX_SIGNATURE_SIZE == STATELESS_SIGNATURE_SIZE);
static_assert(1 + N + 1 + 2 + WOTS_C_CHAINS_SIZE + N == STATEFUL_SIGNATURE_SIZE_MIN);
static_assert(1 + N + 8 + 2 + WOTS_C_CHAINS_SIZE + N * FXMSS_HEIGHT == STATEFUL_SIGNATURE_SIZE_MAX);
} // namespace shrincs_cpp_mirror

int main() {
    using namespace shrincs;
    using namespace shrincs_cpp_mirror;
    printf("{\n");
    printf("  \"PUBKEY_SIZE\": %zu,\n", PUBKEY_SIZE);
    printf("  \"STATEFUL_SIGNATURE_SIZE_MIN\": %zu,\n", STATEFUL_SIGNATURE_SIZE_MIN);
    printf("  \"STATEFUL_SIGNATURE_SIZE_MAX\": %zu,\n", STATEFUL_SIGNATURE_SIZE_MAX);
    printf("  \"STATELESS_SIGNATURE_SIZE\": %zu,\n", STATELESS_SIGNATURE_SIZE);
    printf("  \"SIGNATURE_SIZE_MAX\": %zu,\n", SIGNATURE_SIZE_MAX);
    printf("  \"CONTEXT_SIZE_MAX\": %zu,\n", CONTEXT_SIZE_MAX);
    printf("  \"N\": %zu,\n", N);
    printf("  \"WOTS_CHAIN_BITS\": %u,\n", WOTS_CHAIN_BITS);
    printf("  \"WOTS_CHAIN_MAX\": %u,\n", WOTS_CHAIN_MAX);
    printf("  \"SPHX_LAYER_COUNT\": %u,\n", SPHX_LAYER_COUNT);
    printf("  \"SPHX_XMSS_HEIGHT\": %u,\n", SPHX_XMSS_HEIGHT);
    printf("  \"SPHX_FORS_HEIGHT\": %u,\n", SPHX_FORS_HEIGHT);
    printf("  \"SPHX_FORS_COUNT\": %u,\n", SPHX_FORS_COUNT);
    printf("  \"WOTS_TW_CHAIN_COUNT1\": %u,\n", WOTS_TW_CHAIN_COUNT1);
    printf("  \"WOTS_TW_CHAIN_COUNT2\": %u,\n", WOTS_TW_CHAIN_COUNT2);
    printf("  \"WOTS_TW_CHAIN_COUNT\": %u,\n", WOTS_TW_CHAIN_COUNT);
    printf("  \"WOTS_TW_CHECKSUM_MAX\": %u,\n", WOTS_TW_CHECKSUM_MAX);
    printf("  \"WOTS_TW_CHAINS_SIZE\": %zu,\n", WOTS_TW_CHAINS_SIZE);
    printf("  \"SPHX_XMSS_SIGNATURE_SIZE\": %zu,\n", SPHX_XMSS_SIGNATURE_SIZE);
    printf("  \"HYPERTREE_SIGNATURE_SIZE\": %zu,\n", HYPERTREE_SIGNATURE_SIZE);
    printf("  \"FORS_DIGEST_SIZE\": %zu,\n", FORS_DIGEST_SIZE);
    printf("  \"FORS_SIGNATURE_SIZE\": %zu,\n", FORS_SIGNATURE_SIZE);
    printf("  \"SPHX_TREE_INDEX_BITS\": %u,\n", SPHX_TREE_INDEX_BITS);
    printf("  \"SPHX_DIGEST_TREE_INDEX_SIZE\": %zu,\n", SPHX_DIGEST_TREE_INDEX_SIZE);
    printf("  \"SPHX_DIGEST_LEAF_INDEX_SIZE\": %zu,\n", SPHX_DIGEST_LEAF_INDEX_SIZE);
    printf("  \"SPHX_SIGNATURE_SIZE\": %zu,\n", SPHX_SIGNATURE_SIZE);
    printf("  \"FXMSS_HEIGHT\": %u,\n", FXMSS_HEIGHT);
    printf("  \"FXMSS_INDEX_BITS\": %u,\n", FXMSS_INDEX_BITS);
    printf("  \"WOTS_C_CHAIN_COUNT\": %u,\n", WOTS_C_CHAIN_COUNT);
    printf("  \"WOTS_C_CONSTANT_SUM\": %u,\n", WOTS_C_CONSTANT_SUM);
    printf("  \"WOTS_C_CHAINS_SIZE\": %zu\n", WOTS_C_CHAINS_SIZE);
    printf("}\n");
    return 0;
}
