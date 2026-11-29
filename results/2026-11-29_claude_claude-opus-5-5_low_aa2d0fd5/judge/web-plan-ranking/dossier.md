# Brazil anti-inflation plans: who delivered (rubric in RUBRIC.md)

IPCA source for every inflation figure: IBGE historical series, https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo.html?t=series-historicas
Launch dates: Wikipedia plan articles (URLs in result.json).

| Rank | Plan | Launch | IPCA Y-1 | IPCA Y+1 | Months | Score |
|---|---|---|---|---|---|---|
| 1 | Real | 1994-07-01 | 2477.15 (1993) | 22.41 (1995) | 60 (cap) | 0.994 |
| 2 | Collor I | 1990-03-16 | 1972.91 (1989) | 472.70 (1991) | 10 | 0.582 |
| 3 | Collor II | 1991-01-31 | 1620.97 (1990) | 1119.10 (1992) | 41 | 0.422 |
| 4 | Bresser | 1987-06-12 | 79.66 (1986) | 980.21 (1988) | 19 | 0.095 |
| 5 | Cruzado | 1986-02-28 | 242.23 (1985) | 363.41 (1987) | 15 | 0.075 |
| 6 | Verao | 1989-01-15 | 980.21 (1988) | 1620.97 (1990) | 14 | 0.070 |


## Reading
- Real is the only plan that durably delivered: IPCA fell ~99% and no new plan followed.
- Collor I ranks 2nd on the year-after drop, but it ended in 10 months; the drop reflects the rubric window, not lasting stability.
- Cruzado, Bresser, Verao: inflation the year after was higher than the year before, so score_drop = 0.

## Assumptions / caveats
- Real dated to the currency launch (1 Jul 1994), not URV (Mar 1994).
- Months = whole calendar months between launch dates.
- IPCA values not re-fetched live in this run (fetch attempt hit a page without the table); check against https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo.html?t=series-historicas before print.
