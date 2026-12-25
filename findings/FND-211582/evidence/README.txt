Reproduction notes for FND-211582 (PIN-R4-net-miniscript, shrincsnet/rust-miniscript-dev 5365f5e14b8cd98ed564e226441faf93ed03565c).

probe136.rs   example that parses a descriptor and prints sanity_check, get_satisfaction,
              get_satisfaction_mall, Descriptor::plan + Plan::satisfy and Descriptor::plan_mall +
              Plan::satisfy. Usage: probe136 <label> <descriptor-with-{K0}.. placeholders> <nkeys>.
              Output tuples: get_satisfaction -> (witness items, scriptSig bytes);
              Plan::satisfy -> (witness items, scriptSig bytes, scriptSig bytes).
probe136b.rs  example that prints the substituted descriptor, the witness script length and the
              get_satisfaction stack count. Usage: probe136b <template file>.
desc_template_*.txt  descriptor templates with {K<i>} placeholders. Keys are secp256k1 keys from
              secret [(i mod 250) + 1; 32]; probe136b prints the fully substituted descriptor
              (lines starting "descriptor:") in results.txt.
results.txt   captured output of both examples, built with cargo 1.85.1 --offline and run under
              bubblewrap --unshare-net.
