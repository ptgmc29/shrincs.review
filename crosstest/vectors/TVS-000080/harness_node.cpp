// SPDX-License-Identifier: MIT
// Standalone C++20 verifier harness for PIN-R4-net-node (shrincs::Verify @ d8b78453).
// Compile:
//   g++ -std=c++20 -O2 -DDISABLE_OPTIMIZED_SHA256 -I<bitcoin-dev>/src \
//     harness_node.cpp <bitcoin-dev>/src/crypto/shrincs.cpp \
//     <bitcoin-dev>/src/crypto/sha256.cpp <bitcoin-dev>/src/crypto/hmac_sha256.cpp \
//     <bitcoin-dev>/src/support/cleanse.cpp -o node_verify
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <crypto/shrincs.h>

static std::vector<uint8_t> from_hex(const std::string& s) {
    std::vector<uint8_t> out;
    out.reserve(s.size() / 2);
    for (size_t i = 0; i + 1 < s.size(); i += 2) {
        out.push_back(static_cast<uint8_t>(std::stoul(s.substr(i, 2), nullptr, 16)));
    }
    return out;
}

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::vector<std::string> parts;
        size_t start = 0;
        for (int i = 0; i < 4; ++i) {
            size_t sp = line.find(' ', start);
            std::string tok = (sp == std::string::npos) ? line.substr(start) : line.substr(start, sp - start);
            parts.push_back(tok == "-" ? "" : tok);
            if (sp == std::string::npos) break;
            start = sp + 1;
        }
        if (parts.size() != 4) { std::cout << "ERR\n"; continue; }
        auto msg = from_hex(parts[0]);
        auto sig = from_hex(parts[1]);
        auto ctx = from_hex(parts[2]);
        auto pk = from_hex(parts[3]);
        bool ok = shrincs::Verify(msg, sig, ctx, pk);
        std::cout << (ok ? "1\n" : "0\n");
    }
    return 0;
}
