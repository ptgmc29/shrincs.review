// Runs shrincs::Verify (pinned src/crypto/shrincs.cpp or a mutant of it) over vector lines:
// pubkey msg ctx sig valid comment. Prints one line per vector and a summary.
#include <crypto/shrincs.h>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
static std::vector<unsigned char> hex(const std::string& s)
{
    std::vector<unsigned char> v;
    if (s == "-") return v;
    for (size_t i = 0; i + 1 < s.size(); i += 2) v.push_back(std::stoi(s.substr(i, 2), nullptr, 16));
    return v;
}
int main(int argc, char** argv)
{
    int agree = 0, disagree = 0, flip_accepted = 0;
    for (int a = 1; a < argc; ++a) {
        std::ifstream f(argv[a]);
        std::string line;
        while (std::getline(f, line)) {
            std::istringstream ss(line);
            std::string pk, msg, ctx, sig, valid, comment;
            ss >> pk >> msg >> ctx >> sig >> valid >> comment;
            const bool got = shrincs::Verify(hex(msg), hex(sig), hex(ctx), hex(pk));
            const bool want = valid == "1";
            (got == want ? agree : disagree)++;
            std::printf("%s want=%d got=%d %s\n", got == want ? "OK  " : "DIFF", want, got, comment.c_str());
            if (want) {
                // The byte-flip loop of src/test/shrincs_tests.cpp L44-49 (reference_vectors).
                auto s{hex(sig)};
                const size_t step{s.size() == shrincs::STATELESS_SIGNATURE_SIZE ? size_t{97} : size_t{7}};
                for (size_t pos = 0; pos < s.size(); pos += (pos < 32 ? 1 : step)) {
                    auto bad{s};
                    bad[pos] ^= 1 << (pos % 8);
                    if (shrincs::Verify(hex(msg), bad, hex(ctx), hex(pk))) {
                        ++flip_accepted;
                        std::printf("FLIP accepted: byte %zu of %s\n", pos, comment.c_str());
                    }
                }
            }
        }
    }
    std::printf("SUMMARY agree=%d disagree=%d flip_accepted=%d\n", agree, disagree, flip_accepted);
    return disagree == 0 && flip_accepted == 0 ? 0 : 1;
}
