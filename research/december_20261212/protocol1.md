# Experiment 1. Decimal Gromark with an unrestricted plaintext alphabet

This extends the first open experiment at lionatzion/KryptosCipher revision
2f87cdb3258471e50b282b90b3dd5f49afbc5cd4, docs/ACTIVE_ROADMAP.md.
The local July P27 work is archival. This is a different, nonperiodic family.
Bean (HistoCrypt 2021, section 3) and the October S2 experiment motivate the
recurrence. The December 10 KryptosBot research questions distinguish the
two mixed alphabet case from their fixed side tests.

At each original index use A(C[i]) = M(P[i]) + sign * k[i] modulo 26.
A is the index in one of the ordered catalog alphabets, M is any one to one
letter assignment to 0 through 25. Use k[0..4] = 00000 through 99999,
k[i] = (k[i-5]+k[i-4]) mod 10. Signs +1 and -1. No nulls or rearrangement.
An alphabet rotation adds a constant absorbed in M. A different starting
phase of the stream produces another five digit state already included.
Negating M absorbs a sign in front of the plaintext index.

Use /usr/share/dict/web2, hash in setup_inputs.py, with the 74 context entries
of research/opus_review/keyword_tableau.py at that revision. Uppercase, keep ASCII
letters in order of first use, apply the three October constructions. Append
unused A to Z, append unused letters cyclically after the last distinct key
letter, or place the first result in rows of keyword width and read columns
in keyword alphabetical order. Sort and deduplicate. Retain the catalog as a
compressed sequence of 26 letter lines. Its uncompressed SHA256 is
7394cfd218f58e890a661c35341db0b5255c7693750c500649c2ead82e8c0175.
This includes the October S2 slice where the plaintext alphabet was also
restricted. Do not add overlapping totals. The new variable is unrestricted M.

Test all catalog by primer by sign combinations by exact join without a time cap.
Differences for each repeated plaintext letter must agree, and all first occurrences
must have distinct M values. The span filter is necessary because the digits
range from zero to nine. Both blocks are used throughout. No language score.
A hit is compatible only, with 13 other unobserved alphabet entries left open.
Include all hits, including leading zeros. A control failure invalidates the run.
Before K4 require the planted mapping on 12 novel full round trips and rejection
of each corresponding tampered tuple. Use 16 permutations and 16 independent
uniform strings with the same complete search, seed 2026121201. Check the
vectorized recurrence and join independently via an unfiltered scalar search
on plants 0 and 3, tamper 2 and K4. The genuine K4 call follows these controls.
Retry only to fix implementation issues with a new recorded version.
