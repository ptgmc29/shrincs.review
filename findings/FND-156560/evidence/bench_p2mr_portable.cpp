// Standalone benchmark and differential verification harness for pinned
// shrincsnet/bitcoin-dev@d8b78453 src/crypto/p521.cpp (native __int128 vs
// portable class uint128_t) and src/crypto/shrincs.cpp (stateless/stateful).
// Compiled and run strictly inside an isolated --network none Docker container.

#include <crypto/p521.h>
#include <crypto/shrincs.h>
#include <crypto/sha256.h>

#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <span>
#include <string>
#include <vector>

// Forward-declare forced-portable namespace (compiled from unmodified p521.cpp
// with #undef __SIZEOF_INT128__ and -Dp521=p521_portable).
namespace p521_portable {
bool VerifySchnorr(std::span<const unsigned char> message,
                   std::span<const unsigned char> sig,
                   std::span<const unsigned char> pubkey);
} // namespace p521_portable

#include "vectors_data.h"

static std::vector<unsigned char> FromHex(const char* hex)
{
    std::vector<unsigned char> out;
    for (size_t i = 0; hex[i] != '\0' && hex[i + 1] != '\0'; i += 2) {
        auto val = [](char c) -> unsigned char {
            if (c >= '0' && c <= '9') return static_cast<unsigned char>(c - '0');
            if (c >= 'a' && c <= 'f') return static_cast<unsigned char>(c - 'a' + 10);
            if (c >= 'A' && c <= 'F') return static_cast<unsigned char>(c - 'A' + 10);
            return 0;
        };
        out.push_back(static_cast<unsigned char>((val(hex[i]) << 4) | val(hex[i + 1])));
    }
    return out;
}

struct DecodedP521 {
    std::vector<unsigned char> pk, msg, sig;
    bool valid;
    const char* comment;
};

struct DecodedShrincs {
    std::vector<unsigned char> pk, msg, ctx, sig;
    bool valid;
    const char* comment;
};

int main(int argc, char** argv)
{
    const char* opt_label = (argc > 1) ? argv[1] : "unknown";
    std::cout << "=== Isolated Benchmark (" << opt_label << ") ===\n";
    std::cout << "SHA256 implementation: " << SHA256AutoDetect() << "\n";

    std::vector<DecodedP521> p521_vecs, p521_valid;
    for (const auto& v : kP521Vectors) {
        DecodedP521 d{FromHex(v.pk), FromHex(v.msg), FromHex(v.sig), v.valid, v.comment};
        p521_vecs.push_back(d);
        if (d.valid) p521_valid.push_back(d);
    }

    std::vector<DecodedShrincs> shr_vecs, shr_sl_valid, shr_sf_valid;
    for (const auto& v : kShrincsVectors) {
        DecodedShrincs d{FromHex(v.pk), FromHex(v.msg), FromHex(v.ctx), FromHex(v.sig), v.valid, v.comment};
        shr_vecs.push_back(d);
        if (d.valid && d.sig.size() == shrincs::STATELESS_SIGNATURE_SIZE) shr_sl_valid.push_back(d);
        if (d.valid && d.sig.size() != shrincs::STATELESS_SIGNATURE_SIZE) shr_sf_valid.push_back(d);
    }

    // 1. Differential correctness check across all official pinned vectors.
    size_t p521_pass = 0;
    for (const auto& v : p521_vecs) {
        bool r_nat = p521::VerifySchnorr(v.msg, v.sig, v.pk);
        bool r_por = p521_portable::VerifySchnorr(v.msg, v.sig, v.pk);
        if (r_nat != v.valid || r_por != v.valid) {
            std::cerr << "FAIL p521 vector: " << v.comment << " nat=" << r_nat << " por=" << r_por << " exp=" << v.valid << "\n";
            return 1;
        }
        ++p521_pass;
    }
    size_t shr_pass = 0;
    for (const auto& v : shr_vecs) {
        bool r = shrincs::Verify(v.msg, v.sig, v.ctx, v.pk);
        if (r != v.valid) {
            std::cerr << "FAIL shrincs vector: " << v.comment << " got=" << r << " exp=" << v.valid << "\n";
            return 1;
        }
        ++shr_pass;
    }
    std::cout << "Correctness: p521=" << p521_pass << "/" << p521_vecs.size()
              << " (native==portable==expected), shrincs=" << shr_pass << "/" << shr_vecs.size() << "\n";

    // Pick a representative 32-byte message valid P-521 vector and empty-context stateless SHRINCS vector.
    const DecodedP521* rep_p521 = &p521_valid[0];
    for (const auto& v : p521_valid) {
        if (v.msg.size() == 32) { rep_p521 = &v; break; }
    }
    const DecodedShrincs* rep_sl = &shr_sl_valid[0];
    for (const auto& v : shr_sl_valid) {
        if (v.ctx.empty() && v.msg.size() == 32) { rep_sl = &v; break; }
    }
    const DecodedShrincs* rep_sf = &shr_sf_valid[0];
    for (const auto& v : shr_sf_valid) {
        if (v.ctx.empty() && v.msg.size() == 32) { rep_sf = &v; break; }
    }

    auto bench = [](auto fn, int trials, int iters) {
        // Warmup
        for (int i = 0; i < 20; ++i) {
            if (!fn(i)) { std::cerr << "Unexpected false during warmup\n"; std::exit(2); }
        }
        double sum_ms = 0.0;
        std::vector<double> trial_ms;
        for (int t = 0; t < trials; ++t) {
            auto t0 = std::chrono::steady_clock::now();
            volatile int ok_count = 0;
            for (int i = 0; i < iters; ++i) {
                ok_count += fn(i) ? 1 : 0;
            }
            auto t1 = std::chrono::steady_clock::now();
            if (ok_count != iters) { std::cerr << "Unexpected verify failure\n"; std::exit(2); }
            double ms = std::chrono::duration<double, std::milli>(t1 - t0).count() / iters;
            trial_ms.push_back(ms);
            sum_ms += ms;
        }
        return std::pair<double, std::vector<double>>{sum_ms / trials, trial_ms};
    };

    const int TRIALS = 3;
    const int ITERS = 500;

    auto [p521_nat_rep, t1] = bench([&](int) {
        return p521::VerifySchnorr(rep_p521->msg, rep_p521->sig, rep_p521->pk);
    }, TRIALS, ITERS);
    auto [p521_por_rep, t2] = bench([&](int) {
        return p521_portable::VerifySchnorr(rep_p521->msg, rep_p521->sig, rep_p521->pk);
    }, TRIALS, ITERS);

    auto [p521_nat_cyc, t3] = bench([&](int i) {
        const auto& v = p521_valid[i % p521_valid.size()];
        return p521::VerifySchnorr(v.msg, v.sig, v.pk);
    }, TRIALS, ITERS);
    auto [p521_por_cyc, t4] = bench([&](int i) {
        const auto& v = p521_valid[i % p521_valid.size()];
        return p521_portable::VerifySchnorr(v.msg, v.sig, v.pk);
    }, TRIALS, ITERS);

    auto [shr_sl_rep, t5] = bench([&](int) {
        return shrincs::Verify(rep_sl->msg, rep_sl->sig, rep_sl->ctx, rep_sl->pk);
    }, TRIALS, ITERS);
    auto [shr_sl_cyc, t6] = bench([&](int i) {
        const auto& v = shr_sl_valid[i % shr_sl_valid.size()];
        return shrincs::Verify(v.msg, v.sig, v.ctx, v.pk);
    }, TRIALS, ITERS);
    auto [shr_sf_rep, t7] = bench([&](int) {
        return shrincs::Verify(rep_sf->msg, rep_sf->sig, rep_sf->ctx, rep_sf->pk);
    }, TRIALS, ITERS);

    auto print_row = [](const char* name, double avg, const std::vector<double>& ts) {
        std::cout << std::fixed << std::setprecision(4)
                  << "  " << std::left << std::setw(34) << name
                  << " avg=" << avg << " ms  (trials: "
                  << ts[0] << ", " << ts[1] << ", " << ts[2] << ")\n";
    };

    print_row("p521 native (single repeated)", p521_nat_rep, t1);
    print_row("p521 portable (single repeated)", p521_por_rep, t2);
    print_row("p521 native (cycle 34 valid)", p521_nat_cyc, t3);
    print_row("p521 portable (cycle 34 valid)", p521_por_cyc, t4);
    print_row("shrincs stateless (single rep)", shr_sl_rep, t5);
    print_row("shrincs stateless (cycle 7)", shr_sl_cyc, t6);
    print_row("shrincs stateful (control)", shr_sf_rep, t7);

    double ratio_rep = p521_por_rep / p521_nat_rep;
    double ratio_cyc = p521_por_cyc / p521_nat_cyc;
    std::cout << std::fixed << std::setprecision(3)
              << "Slowdown ratio (portable/native): single_repeated=" << ratio_rep
              << "x, cycle_34=" << ratio_cyc << "x\n";

    // Exact block check count (N_max = 79973 checks in a 4,000,000-WU consensus-valid block;
    // see block_budget.py for exact byte accounting).
    constexpr int N = 79973;
    double nat_0x07_lb_s = N * (p521_nat_rep + shr_sl_rep) / 1000.0;
    double por_0x07_lb_s = N * (p521_por_rep + shr_sl_rep) / 1000.0;
    double por_p521_only_s = N * p521_por_rep / 1000.0;
    double nat_p521_only_s = N * p521_nat_rep / 1000.0;

    std::cout << std::fixed << std::setprecision(2)
              << "Direct measured 1-thread block time (N=" << N << ", excluding BIP 340):\n"
              << "  Native __int128  0xc4 P-521 only: " << nat_p521_only_s << " s (vs 150 s: " << (nat_p521_only_s / 150.0) << "x)\n"
              << "  Native __int128  0x07 P521+SHR:   " << nat_0x07_lb_s << " s (vs 150 s: " << (nat_0x07_lb_s / 150.0) << "x)\n"
              << "  Portable uint128 0xc4 P-521 only: " << por_p521_only_s << " s (vs 150 s: " << (por_p521_only_s / 150.0) << "x)\n"
              << "  Portable uint128 0x07 P521+SHR:   " << por_0x07_lb_s << " s (vs 150 s: " << (por_0x07_lb_s / 150.0) << "x)\n";

    // Scaled to doc/p2mr-pqc.md L309-313 (0.9 ms P-521, 0.6 ms stateless SHRINCS, 0.03 ms BIP 340)
    double doc_nat_0x07_s = N * (0.9 + 0.6 + 0.03) / 1000.0;
    double doc_por_p521_s = N * (0.9 * ratio_rep) / 1000.0;
    double doc_por_0x07_s = N * (0.9 * ratio_rep + 0.6 + 0.03) / 1000.0;
    std::cout << "Doc-scaled (doc/p2mr-pqc.md L309-313, single-repeated ratio " << ratio_rep << "x, N=" << N << "):\n"
              << "  Native __int128  0x07 hybrid:     " << doc_nat_0x07_s << " s (vs 150 s: " << (doc_nat_0x07_s / 150.0) << "x)\n"
              << "  Portable uint128 0xc4 P-521 only: " << doc_por_p521_s << " s (vs 150 s: " << (doc_por_p521_s / 150.0) << "x)\n"
              << "  Portable uint128 0x07 hybrid:     " << doc_por_0x07_s << " s (vs 150 s: " << (doc_por_0x07_s / 150.0) << "x)\n";

    return 0;
}
