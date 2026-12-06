# Testes complementares

Antes do teste com um milhão de pontos, foram usados três conjuntos sintéticos: `(n=10000,k=4)`, `(n=100000,k=8)` e `(n=100000,k=32)`. As coordenadas eram inteiras, uniformes entre −10000 e 10000, e os primeiros `k` pontos foram usados como centros. As sementes foram `20261206`, `20261207` e `20261208`.

Essas entradas foram criadas separadamente do gerador do Mackenzie. Seus tempos não entram na tabela principal do relatório.

Foram testados os três modos com 1, 2, 4, 8 e 12 threads, além do sequencial: cinco medições após um aquecimento por configuração, totalizando 240 medições. O runtime informou que a afinidade solicitada não era suportada. A tabela abaixo mostra o recorte de quatro threads.

| Pontos | Grupos | Modo, 4 threads | Média (ms) | Desvio padrão (ms) | Speedup |
| ---: | ---: | --- | ---: | ---: | ---: |
| 10000 | 4 | assign-only | 7,827 | 0,803 | 1,80 |
| 10000 | 4 | separate | 9,947 | 1,154 | 1,42 |
| 10000 | 4 | fused | 8,564 | 3,724 | 1,65 |
| 100000 | 8 | assign-only | 57,451 | 16,089 | 2,61 |
| 100000 | 8 | separate | 49,919 | 6,224 | 3,01 |
| 100000 | 8 | fused | 44,987 | 2,396 | 3,34 |
| 100000 | 32 | assign-only | 697,606 | 20,394 | 3,28 |
| 100000 | 32 | separate | 778,687 | 43,278 | 2,93 |
| 100000 | 32 | fused | 692,533 | 43,445 | 3,30 |

O modo mais rápido variou conforme a entrada. Como número de pontos, grupos, distribuição e centros mudaram, esses testes não isolam o efeito de um único parâmetro.

Também foram feitas 160 verificações com `DEBUG`, incluindo o exemplo do guia, empates, grupos vazios, centros duplicados, um único grupo e casos aleatórios pequenos. Nesses casos foram conferidos os centros e as atribuições dos pontos.

- [Resultados completos](complementares_resumo.csv)
- [Tempos individuais](complementares_tempos_brutos.csv)
- [Entradas e sementes](complementares_entradas.json)
- [Ambiente](complementares_ambiente.json)
- [Verificações de correção](complementares_correcao.csv)
