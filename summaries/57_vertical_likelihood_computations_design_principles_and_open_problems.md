# Chapter 57. Vertical Likelihood Computations, Design Principles and Open Problems after the Claimed Separation

<!-- cite:begin -->
From *P = RP: A Monte Carlo Program for P versus NP* by Nick Polson and Vadim Sokolov (2026), chapter 57. Cite as Polson and Sokolov (2026), *P = RP: A Monte Carlo Program for P versus NP*, edition 1, https://doi.org/10.5281/zenodo.25339300. Book page: https://vsokolov.org/books/p_equals_rp/. Source: https://github.com/VadimSokolov/p_equals_rp.
<!-- cite:end -->

This chapter collects the Monte Carlo material around the claimed separation of the first new chapter: Valiant's two theorems, permanents as volumes, the history of volume computation and mixing on permutations, the probabilistic method, nested sampling and vertical likelihood with implementations for N queens up to N = 20, Rubinstein's cross entropy method, latent variable methods, design principles for a Monte Carlo route to P = RP, the GRH connection, the verification status of the claim, exact level set structure for N up to 9, and open problems. The conditional approximation scheme with explicit N dependence is in the chapter on rigorous theorems.

## From the literature

Valiant (1979); Dyer, Frieze and Kannan (1991); Diaconis and coauthors; Alon and Spencer; Skilling (2006); Murray, MacKay, Ghahramani and Skilling; Polson and Scott (2014); Rubinstein; Edwards and Sokal; Burgisser (2000).

## New results

<!-- results:begin -->
- [Spectral gaps of the queens level sets for N from 6 to 9](../RESULTS.md#level_set_gaps_n6_9) (Table 57.7, page 271; computed): Exact spectral gaps of the transposition chain on the level sets of the attack count for N from 6 to 9; the two lowest levels are disconnected except at N = 8, level one. New in this book.
- [Mixing of the transposition chain on the queens level sets from level two](../RESULTS.md#queens_mixing_problem_revised) (Open Problem 57.9, page 271; open): Prove that for every N at least 6 and s at least 2 the level set is connected under transpositions with spectral gap at least c over N to the a. New in this book.
- [Improving the identity test by using the hard polynomials directly](../RESULTS.md#pit_from_hard_polynomials_problem) (Open Problem 57.10, page 273; open): Check the identity testing proposition in full and ask whether the double exponential form improves with the polynomials of the proof used directly as hard functions. New in this book.
- [Is the queens generating polynomial VNP complete](../RESULTS.md#queens_polynomial_completeness) (Open Problem 57.11, page 273; open): Decide whether the generating polynomial of the N queens solutions is complete for VNP under projections. New in this book.
<!-- results:end -->

## Key terms

vertical likelihood, nested sampling, cross entropy, latent variables, level sets, spectral gap, design principles, promise RP
