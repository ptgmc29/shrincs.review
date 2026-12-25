// TASK-045387 node driver (MIT). Links only PIN-R4-net-node src/crypto/shrincs.cpp + sha256.cpp at d8b78453.
//
// Reads vectors.tsv (one row per line: id op seed sf_structure msg ctx pubkey sig, hex, '-' = empty) on stdin
// and prints "id<TAB>verdict" per row, flushed per line: 1 = shrincs::Verify true, 0 = false, E = bad input
// line. A missing line in the output means the process died on that row (an assert, for example): that is a
// divergence too, and merge_results.py reports it.
//
// Build (no full bitcoin build; portable SHA-256 transform; asserts stay on):
//   g++ -std=c++20 -O2 -Wall -DDISABLE_OPTIMIZED_SHA256 -Iupstream/node/src -o node-verify \
//       node_verify.cpp upstream/node/src/crypto/shrincs.cpp upstream/node/src/crypto/sha256.cpp
#include <crypto/shrincs.h>

#include <cstdio>
#include <iostream>
#include <optional>
#include <span>
#include <sstream>
#include <string>
#include <vector>

static std::optional<std::vector<unsigned char>> Unhex(const std::string& s)
{
    std::vector<unsigned char> out;
    if (s == "-") return out;
    if (s.size() % 2) return std::nullopt;
    auto nib = [](char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return -1;
    };
    out.reserve(s.size() / 2);
    for (size_t i = 0; i < s.size(); i += 2) {
        const int hi{nib(s[i])}, lo{nib(s[i + 1])};
        if (hi < 0 || lo < 0) return std::nullopt;
        out.push_back(static_cast<unsigned char>(hi << 4 | lo));
    }
    return out;
}

int main()
{
    std::string line;
    while (std::getline(std::cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        std::vector<std::string> f;
        std::stringstream ss{line};
        std::string col;
        while (std::getline(ss, col, '\t')) f.push_back(col);
        if (f.size() != 8) {
            std::printf("%s\tE\n", f.empty() ? "?" : f[0].c_str());
            std::fflush(stdout);
            continue;
        }
        const auto msg{Unhex(f[4])}, ctx{Unhex(f[5])}, pk{Unhex(f[6])}, sig{Unhex(f[7])};
        if (!msg || !ctx || !pk || !sig) {
            std::printf("%s\tE\n", f[0].c_str());
            std::fflush(stdout);
            continue;
        }
        const bool ok{shrincs::Verify(std::span{*msg}, std::span{*sig}, std::span{*ctx}, std::span{*pk})};
        std::printf("%s\t%d\n", f[0].c_str(), ok ? 1 : 0);
        std::fflush(stdout);
    }
    return 0;
}
