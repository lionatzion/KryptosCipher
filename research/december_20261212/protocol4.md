# Experiment 4. Alternating parity and affine recurrences

The November parity dossier notes 11 independent differences. It leaves the
generator open. Five previous states follow the length used in the project's
Gromark and binary recurrence work, with a different arithmetic here.
Use direct alignment, C_index = M(P) + K mod 26. Cipher indices are standard
or KRYPTOS. M is any injective inner substitution. Examine these requirements.

1. Modulo 13 the shift follows an affine recurrence of order at most five, with
   every coefficient, constant and initial value allowed. No parity assumption.
   Includes all such shift recurrences mod 26 and an independent parity stream.
2. For either parity phase let K[i] = 2 U[i] + ((i+phase) mod 2) with U following
   such an affine recurrence mod 13. Also test the looser mod 13 requirement
   without checking parity. Subtract b times (i mod 2) before testing, with
   b = +1 or -1. Complementing parity adds a harmless constant. Multiplication
   by two is invertible in this field. The direct first case is b = 0.

For each b and each alphabet, the difference between positions with the same
known letter cancels M. For the adjusted shift the 5 first differences follow
a homogeneous linear recurrence with the original taps. All 13^5 tap vectors
times all 13^5 starting difference vectors are covered by elimination on
eleven rows. Shorter recurrences can be padded with zero taps. No resets,
digit reduction modulo 10, moving alphabet or permutation. This is a necessary
test only. A consistent row system would require further work to prove an
injective lift, predict unknown text or establish mechanism. No scores, no
promotion by compatibility. Report all surviving tap tuples and ranks.
Before real data demand recovery and tamper rejection for 16 seeded plants
(seed 2026121204). Apply the same tests to the 32 fixed negative controls.
Verify any zero result with a second method using the affine sequence directly.
