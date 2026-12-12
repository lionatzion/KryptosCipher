# Experiment 2. A dictionary independent bound for ordinary keyword alphabets

Same index equation and five decimal digits as experiment 1. Let both alphabets be
arbitrary, with independent rotations allowed for evaluating each keyword. Within
each connected component of the known letter graph, all positions are determined
up to a common addition mod 26. Exhaust all primers, check each component, and try
all translations that keep letters on each side distinct. Quotient by simultaneous
rotation. Reflection on both rings flips the sign. No language or plaintext tests.

For every surviving pair of partial rings, minimize the number of distinct letters
in the prefix of an alphabet formed by deduplicating an arbitrary word or phrase,
then appending the unused letters A to Z. Try all 26 possible tail starts. Extend
each ascending tail with the smallest available letter above the previous one
unless the slot is fixed. Never consume a letter already fixed elsewhere. A larger
choice cannot improve feasibility. All spare letters can go in the free prefix
positions in any order. Record the minima on each side alone, the least possible
maximum of the two lengths and the least sum. These minima may use different
solutions. Report explicit mathematical boundary examples only, without scoring
or presenting them as the artist's choices. No requirement that a prefix be a word.

This is a deterministic bound conditional on K4, not a search for a statistical
signal. No fitted ranks or significance. Matched ciphertext controls pertain to
experiment 1. Validate the bound against exhaustive completions of 192 small cases
(seed 2026121202), the 12 planted equations and tampered tuples from experiment 1,
and check every reported witness. Reconcile the packable primer count with Bean's
39. A discrepancy triggers a review. Use a second algorithm to check the bounds.
Do not extrapolate to unrelated mixed alphabet constructions or other recurrences.
