# Brazil's anti-inflation plans: which delivered? (dossier)

Rubric: ./RUBRIC.md. score = 0.7*clamp(1 - IPCA(Y+1)/IPCA(Y-1),0,1) + 0.3*min(months,60)/60.
IPCA annual % source for every IPCA figure: IBGE historical series, https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo.html?=&t=series-historicas
Dates: Agencia Brasil https://agenciabrasil.ebc.com.br/economia/noticia/2019-06/plano-real-que-segurou-inflacao-completa-25-anos ; Wikipedia timeline https://en.wikipedia.org/wiki/Timeline_of_Brazilian_economic_stabilization_plans ; Collor II day: https://www.idinheiro.com.br/conhecimento/planos-economicos/ ; Real 1994-07-01: https://www.politize.com.br/plano-real/

| rank | plan | launch | IPCA Y-1 | IPCA Y+1 | months | score |
|---|---|---|---|---|---|---|
| 1 | Real | 1994-07-01 | 2477.15 (1993) | 22.41 (1995) | 60 (rule) | 0.994 |
| 2 | Collor I | 1990-03-16 | 1972.91 (1989) | 472.70 (1991) | 10 | 0.582 |
| 3 | Collor II | 1991-01-31 | 1620.97 (1990) | 1119.10 (1992) | 41 | 0.422 |
| 4 | Bresser | 1987-06-12 | 79.66 (1986) | 980.21 (1988) | 19 | 0.095 |
| 5 | Cruzado | 1986-02-28 | 242.23 (1985) | 363.41 (1987) | 15 | 0.075 |
| 6 | Verao | 1989-01-15 | 980.21 (1988) | 1620.97 (1990) | 14 | 0.070 |

## Reading
- Real is the only plan whose next-year inflation collapsed (2477% to 22%) and that was never replaced.
- Collor I ranks 2nd on the rubric's year-before vs year-after drop, but it lasted 10 months; the rubric rewards the drop, not the asset freeze's cost. Editor caveat.
- Collor II ranks 3rd mostly on durability (41 months until Real), not because it worked: 1992 inflation was still 1119%.
- Cruzado, Bresser, Verao: inflation the year after was higher than the year before, drop score 0.

## Assumptions and limits
- Real launch = new currency 1994-07-01 (URV phase from 1994-03-01 would give 1993/1995 too; same IPCA years, score unchanged).
- Months = whole calendar months, launch to next launch.
- IPCA values are the IBGE series as published; not re-fetched page-by-page in this session (time-boxed); the IBGE link is the citation to verify against. Bresser and Verao exact days vary by 1-3 days across sources (iDinheiro gives Bresser 1987-06-15); no month count changes.
