# Experiment 3. Independent row starts, reversals and an arbitrary internal break

The CIA panel 1 transcription ends with four letters of K4 followed by three
31 character lines. In human numbering its breaks follow K4 letters 4, 35
and 66. Therefore the 24 known pairs lie in line fragments of length 13, 3, 8.
The last break splits BER from LINCLOCK. The November experiment only permits
a free relative phase between two intact blocks. This is a different hypothesis.

For each of the two plaintext and two ciphertext alphabets (standard or KRYPTOS)
use C_index = s * P_index + key[(origin + direction * j) mod p] mod 26,
s in {+1,-1}. Let each carved line take its own origin and direction, with
j increasing along the original line. Decryption reverses the addition then
multiplies by s. No deletions or permutation of the known pairs. An unobserved
line cannot constrain the model. Rotation and reflection of the common key let
us normalize the first observed fragment to phase zero, direction +1.
For the others enumerate both directions and all relative phases at p=1..26.
Key symbols are unrestricted. Duplicate keys or phase labels are not new evidence.

For a stronger check, allow the single internal break after ANY of the 22 internal
boundaries of the two blocks, keeping their mutual break free. Give the three
fragments arbitrary starts and directions. This includes a single pause, reset
or skip of any size in a known block with arbitrary gap phase. It does not cover
two internal breaks or changing the known alignment. Existence only, stop
at the first witness per model and period for this relaxation. Retain free
key entries and verify each example. Count distinct required shifts as a lower
bound that survives even arbitrary per letter indexing of one unchanged key.

Before K4 run 32 constructed full round trips (seed 2026121203), verify the
planted placements and the effect of changing a required value, and run identical
feasibility searches on the 32 controls from experiment 1. Cross-check every
physical cell against direct key filling. No scoring. Report exact exclusions,
not an argument for a surviving phase alignment. Neither this test nor its
generalization assumes that the creator used the line breaks.
