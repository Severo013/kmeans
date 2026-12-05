# Tracker de Progresso do Projeto

### Checkpoint 1 - 30/11/2026 - 23:56

- Repositório inicializado
- Organização do projeto
- Primeiros passos para entender o problema

Pensamento principal: Como paralelizar a atribuição de pontos?
- Provavelmente é o verdadeiro gargalo do algoritmo, já que cada ponto precisa calcular a sua distância dos centróides - aumenta com o número de pontos e com o número de clusters.

Solução proposta:
parallel for com variáveis privadas e reduction em flips -- O objetivo é dividir os pontos entre as threads, já que o cálculo da distância de um ponto não depende do cálculo dos outros.

Próximo objetivo: Testar uma implementação de paralelização

### Checkpoint 2 - 05/12/2026 - 

- Paralelizamos primeiro o laço de atribuição de pontos, decidimos fazer as implementações por partes
- Utilizamos parallel for schedule(static) e um reduction em flips
- Criamos um diretório e Makefile específicos para a versão paralelizada do código

Resultados até então:
Com 500 mil pontos e 50 centros, as medianas de três execuções do laço principal foram 108,5 ms na referência sequencial e 101,7 ms, 55,7 ms e 31,1 ms com 1, 2 e 4 threads, respectivamente.