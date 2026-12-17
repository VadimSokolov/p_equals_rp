# Chapter 17. VP versus VNP: What a Claimed Algebraic Separation Would Say About P = RP

<!-- cite:begin -->
From *P = RP: A Monte Carlo Program for P versus NP* by Nick Polson and Vadim Sokolov (2026), chapter 17. Cite as Polson and Sokolov (2026), *P = RP: A Monte Carlo Program for P versus NP*, edition 1, https://doi.org/10.5281/zenodo.25339300. Book page: https://vsokolov.org/books/p_equals_rp/. Source: https://github.com/VadimSokolov/p_equals_rp.
<!-- cite:end -->

This chapter discusses a claimed proof that VP differs from VNP over every field, released by Anthropic in 2026 with a Lean development. The claim is unrefereed and no human mathematician has checked the proof; every consequence drawn from it is conditional on it. The chapter states the claim, recalls randomized polynomial time, gives a reader's map of the proof, explains why the Boolean world is untouched, and derives from the claim a deterministic identity test in time 2^{2^{O((log n)^{3/4})}} by the method of Kabanets and Impagliazzo. It does not prove P = RP and does not claim that the separation does.

## From the literature

Valiant (1979); Kabanets and Impagliazzo (2004); Nisan and Wigderson (1994); Kaltofen and Burgisser on factors of circuits; the claimed theorem of Claude (Anthropic, 2026) with its status; the OpenAI preprint of 23 November 2026 (not examined); Impagliazzo, Kabanets and Wigderson (2002); Guo, Kumar, Saptharishi and Solomon (2019).

## New results

<!-- results:begin -->
- [Deterministic identity test from the claimed permanent bound](../RESULTS.md#pit_from_claimed_permanent_bound) (Proposition 17.8, page 73; conditional on The claimed theorem of Claude (Anthropic), 2026, which is unrefereed and unchecked by a human mathematician; the bit size restriction of the remark on what needs checking): If the claimed superpolynomial bound for the permanent holds, identity testing for circuits of polynomial formal degree is deterministic and runs in time 2^{2^{O((log n)^{3/4})}}. New in this book.
- [The arithmetic barrier of Kabanets and Impagliazzo if the claim holds](../RESULTS.md#ki_barrier_discharged_if_claim) (Corollary 17.7, page 73; conditional on The claimed theorem of Claude (Anthropic), 2026, unrefereed): If the claimed lower bound for the permanent holds, the arithmetic disjunct in the Kabanets and Impagliazzo implication from P = RP is already true. New in this book.
- [The exponent of the permanent bound sets the speed of identity testing](../RESULTS.md#permanent_bound_exponent_sets_pit_speed) (Table 17.2, page 75; conditional on The lower bound for the permanent in each row of the table): For each exponent in a lower bound for the permanent, the generator argument gives a deterministic identity test whose time is read off from a table. New in this book.
<!-- results:end -->

## Key terms

VP, VNP, permanent, Hamiltonian cycle polynomial, identity testing, Kabanets Impagliazzo, hardness versus randomness, claimed theorem, Lean formalization
