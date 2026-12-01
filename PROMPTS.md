# Prompts utilizados no projeto

### 1. Análise e anotação do código

Prompt:
Analise a implementação sequencial K-Means contida no repositório e anote as seções do código de forma objetiva e explicativa, especialmente em seções críticas candidatas à paralelização. Gere um guia em Markdown para documentar e acompanhar o funcionamento do código atual. Não altere nada no código.

Resultado:
Analisei a implementação sequencial e deixei dois materiais para você acompanhar:

- Guia de leitura (GUIA_KMEANS.md): explica a entrada, os vetores, cada etapa do laço, um exemplo numérico e as dependências importantes para paralelizar.
- Código anotado (kmeans.c): comentários nos trechos principais, sem alterar a lógica.

O ponto mais importante a resolver antes da paralelização é o grupo vazio: o código divide a soma por count[i] sem verificar se ele é zero. Na versão paralela, flips, sum e count também exigirão reduções para evitar corridas de dados.

Conferi que o código executável permaneceu idêntico ao original. Não executei o programa porque não há compilador C disponível neste ambiente.