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