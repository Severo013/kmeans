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

### Checkpoint 2 - 05/12/2026 - 21:55

- Paralelizamos primeiro o laço de atribuição de pontos, decidimos fazer as implementações por partes
- Utilizamos parallel for schedule(static) e um reduction em flips
- Criamos um diretório e Makefile específicos para a versão paralelizada do código

Resultados até então:
Com 500 mil pontos e 50 centros, as medianas de três execuções do laço principal foram 108,5 ms na referência sequencial e 101,7 ms, 55,7 ms e 31,1 ms com 1, 2 e 4 threads, respectivamente.

- Depois disso decidimos paralelizar a soma e contagem dos pontos
- Os resultados não foram muito satisfatórios no geral, mas saíram na frente em casos de uso específicos, o que fez com que os mantêssemos como opção de execução
- Percebemos que o loop de contagem de soma também pode ser fundido com o loop de atribuição e seria um bom candidato à paralelização. E criamos uma versão do código que faz essa fusão (precisa de benchmark aprofundado)
- Um possível erro de divisão por 0 foi corrigido em todas as versões -- ele podia aparecer quando em uma execução um grupo não tivesse nenhum ponto atribuído.
- Handover preparado pra fase final (benchmark e escrita de relatório)

### Checkpoint 3 - 06/12/2026 - 13:20

- Realizamos os testes manuais da parte sequencial e paraleliada.
- Testes realizados 5 vezes para cada combinação, com 1, 2, 4, 8 e 12 threads, 50 grupos, 1.000.000 pontos, 3 dimenões, intervalos de coordanadas entre -100 e 100 e a semente para reprodução setada como 20261206. [Documentação dos testes](/resultados/)
- Gerados os gráficos e os dados para as discussões e refelxões.
- Revisão do projeto e documentação.
    Resultados?
  Chegamos a conclusão da configurações mais indicada para a aplicação. [README](/README.md)