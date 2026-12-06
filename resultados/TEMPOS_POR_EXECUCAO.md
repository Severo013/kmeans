# Tempos das cinco execuções

Entrada: 50 grupos e um milhão de pontos. Valores em milissegundos. A ordem global e a origem manual ou automática de cada medição estão nos [dados brutos](tempos_brutos.csv).

| Versão | Threads | Execução 1 | Execução 2 | Execução 3 | Execução 4 | Execução 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sequencial | 1 | 44383,230 | 44139,954 | 43128,195 | 41692,538 | 40914,825 |
| Fused | 1 | 44031,744 | 43540,052 | 44903,762 | 43531,497 | 43620,351 |
| Fused | 2 | 22158,622 | 22193,736 | 22450,208 | 22938,479 | 26032,696 |
| Fused | 4 | 15438,718 | 12475,162 | 13394,707 | 12334,742 | 14776,994 |
| Fused | 8 | 9746,547 | 9554,347 | 9689,824 | 9080,619 | 9569,129 |
| Fused | 12 | 8252,038 | 8854,963 | 8580,100 | 10111,671 | 9421,265 |

[Médias e desvios padrão](resumo.csv)
