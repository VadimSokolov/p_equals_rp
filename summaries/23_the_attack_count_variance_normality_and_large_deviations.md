# Chapter 23. The Attack Count: Variance, Normality and Large Deviations

<!-- cite:begin -->
From *P = RP: A Monte Carlo Program for P versus NP* by Nick Polson and Vadim Sokolov (2026), chapter 23. Cite as Polson and Sokolov (2026), *P = RP: A Monte Carlo Program for P versus NP*, edition 1, https://doi.org/10.5281/zenodo.25339300. Book page: https://vsokolov.org/books/p_equals_rp/. Source: https://github.com/VadimSokolov/p_equals_rp.
<!-- cite:end -->

This chapter studies the number of attacking pairs of a uniform random permutation, the energy of the N queens problem. It gives the finite N maximum entropy form of the rate function, an exact variance formula with limit 61N/90, a central limit theorem with all cumulants of order N, a lower tail estimate at linear scale, the failure of a moderate deviation principle in the upper tail, a criterion for it in the lower tail, and thermodynamic integration computations of the rate function for N up to 24. The large deviation principle itself is reduced to the existence and smoothness of the pressure and remains open.

## From the literature

Simkin (2023); Feray (2018) on weighted dependency graphs; Csiszar (1975) and Dembo and Zeitouni (1998) on the Gibbs variational principle and the Gartner Ellis theorem; Zhao, Bai, Chao and Liang (1997); Milman and Schechtman on Maurey's inequality.

## New results

<!-- results:begin -->
- [Simkin entropy in reduced form](../RESULTS.md#reduced_simkin_entropy) (Lemma 23.2, page 95; proved): Simkin entropy of a queenon rewritten with the entropy of empty diagonals, giving a minimum formula for alpha minus one. New in this book.
- [Inverse temperature is the slope of the finite N rate function](../RESULTS.md#temperature_is_slope_of_rate) (Corollary 23.4, page 96; proved): At finite N the Chernoff rate function has derivative minus the inverse temperature at which the mean attack count is cN. New in this book.
- [Exponential lower tail of the attack count at linear scale](../RESULTS.md#lower_tail_linear_scale) (Lemma 23.5, page 97; proved): The number of attacks of a uniform permutation is below (2/3 minus epsilon)N with probability exponentially small in N, for every epsilon. New in this book.
- [Large deviation principle from the pressure](../RESULTS.md#ldp_from_pressure) (Proposition 23.6, page 97; conditional on The pressure exists and is differentiable on (0, infinity)): If the pressure of the tempered queens model exists and is differentiable on the positive half line, the attack count satisfies a large deviation principle on (0, 2/3). New in this book.
- [Exact variance of the attack count](../RESULTS.md#exact_variance_attack_count) (Theorem 23.8, page 98; proved): The variance of the number of attacking pairs of a uniform permutation is an explicit rational function of N on each parity class, with limit 61N/90. New in this book.
- [Limit shape of the attack count](../RESULTS.md#attack_count_limit_shape_problem) (Open Problem 23.7, page 98; open): Prove that the pressure of the tempered queens model exists, is differentiable, and has the limit minus alpha plus one at infinity, and find its variational formula. New in this book.
- [Cumulant bounds and central limit theorem for the attack count](../RESULTS.md#attack_count_clt) (Theorem 23.9, page 99; proved): Every cumulant of the attack count is of order N, and the standardized count is asymptotically normal with all moments; the proof uses weighted dependency graphs of Feray. New in this book.
- [The upper tail of the attack count is not Gaussian](../RESULTS.md#upper_tail_not_gaussian) (Proposition 23.10, page 101; proved): Queens on one diagonal make the upper tail of the attack count heavier than Gaussian beyond N to the three quarters, and the moment generating function grows faster than exp(N). New in this book.
- [A criterion for the lower tail moderate deviation principle](../RESULTS.md#lower_tail_mdp_criterion) (Proposition 23.11, page 102; conditional on Uniform continuity of the tilted variance per queen at beta = 0, which is the open problem on moderate deviations): If the tilted variance per queen is continuous at zero temperature uniformly in N, the lower tail of the attack count has the Gaussian moderate deviation rate with constant 45/61. New in this book.
- [Third cumulant bound for the tilted attack count](../RESULTS.md#lower_tail_mdp_problem) (Open Problem 23.12, page 103; open): Prove that the third cumulant of the attack count under the tilted law is of order N uniformly for small inverse temperatures. New in this book.
<!-- results:end -->

## Key terms

attack count, rate function, pressure, tempered law, exact variance, central limit theorem, cumulants, moderate deviations, Gartner Ellis
