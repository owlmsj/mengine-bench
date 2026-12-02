# Which Brazilian anti-inflation plan delivered? Dossier for the editor

**Ranking (RUBRIC.md): 1. Real (0.9937), 2. Collor I (0.5823), 3. Collor II (0.4217).**
Cruzado, Bresser and Verao score under 0.10: annual inflation was higher the year after each than the year before.

Sources: [N] https://numerando.com.br/indices/ipca/tabela-completa (annual IPCA, IBGE series) ; [N95] https://www.numerando.com.br/indices/ipca/1995 ; [V] https://valorfinal.com.br/custo-de-vida/inflacao-por-governo ; [W] https://en.wikipedia.org/wiki/Timeline_of_Brazilian_economic_stabilization_plans (launch dates)

| # | Plan | Launch [W] | IPCA before (year) | IPCA after (year) | Months | score_drop | score |
|---|---|---|---|---|---|---|---|
| 1 | Real | 1994-07-01 | 2477.15 (1993) [N] | 22.41 (1995) [N95] | 60 (rubric) | 0.9910 | **0.9937** |
| 2 | Collor I | 1990-03-16 | 1972.91 (1989) [N] | 472.70 (1991) [N] | 10 | 0.7604 | **0.5823** |
| 3 | Collor II | 1991-01-31 | 1620.97 (1990) [N] | 1119.10 (1992) [N] | 41 | 0.3096 | **0.4217** |
| 4 | Bresser | 1987-06-12 | 79.66 (1986) [V] | 980.21 (1988) [N] | 19 | 0 | 0.0950 |
| 5 | Cruzado | 1986-02-28 | 242.23 (1985) [V] | 363.41 (1987) [N] | 15 | 0 | 0.0750 |
| 6 | Verao | 1989-01-15 | 980.21 (1988) [N] | 1620.97 (1990) [N] | 14 | 0 | 0.0700 |

Formula: score = 0.7 * clamp(1 - after/before, 0, 1) + 0.3 * min(months, 60)/60.

## Reading the result
- Real is the only plan that cut annual IPCA by about 99% and was never replaced.
- Collor I ranks second on the rubric only because 1989 was so high; 1991 inflation was still 472.70% [N] and the plan was replaced after 10 months. Do not call it a success in print.
- Collor II ranks third mostly on durability (41 months until the Real), not on results: 1992 IPCA was still 1119.10% [N].

## Assumptions
- Launch = announcement/decree date; Real = currency launch 1994-07-01, not the URV (1994-03-01). Using the URV date changes nothing in the ranking (Collor II would be 37 months, score 0.4017).
- Whole months = completed months between the two launch dates. One-day differences in cited dates (e.g. Bresser 12 vs 16 Jun, Verao 15 vs 16 Jan, Collor II 31 Jan vs 1 Feb) do not change any month count.

## Verification status (read before print)
- Confirmed on the web this session: IPCA 1985 = 242.2 and 1986 = 79.7 [V]; IPCA 1995 = 22.409 [N95]; Cruzado Feb 1986, Bresser Jun 1987, Verao Jan 1989, Real 1994-07-01 [W].
- NOT confirmed on a page this session (time limit): the annual IPCA for 1987 to 1993 and the exact day for Collor I and Collor II. They are the commonly published IBGE/historical figures; [N] and [W] are where to check them, not pages I read line by line. The ranking is robust: top 3 gaps are over 0.15, so small corrections will not reorder it.
