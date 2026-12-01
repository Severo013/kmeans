# Guia de leitura do K-means sequencial

Este guia descreve o comportamento **atual** de `kmeans.c`. O programa executa
K-means em pontos com três coordenadas e recebe os centros iniciais pela entrada
padrão. Ele não escolhe centros aleatórios por conta própria.

## Arquivos do projeto

| Arquivo | Papel |
| --- | --- |
| `kmeans.c` | Implementação sequencial e saída dos centros finais. |
| `geninput.py` | Gera centros e pontos aleatórios no formato esperado; usa sintaxe de Python 2. |
| `Makefile` | Compila o executável e define alvos `all`, `clean` e `run`. |
| `D` | Script que inicia `./kmeans`, lendo da entrada padrão. |
| `problemset.pdf` | Enunciado original; a parte de K-means aparece nas páginas finais. |

O `Makefile` usa `-O3` para otimização e `-lm` na ligação. A variável `DEBUG`
está vazia por padrão; ativá-la com `-DDEBUG` faz aparecer a lista de pontos
e grupos na saída. `kmeans.c` inclui `math.h`, mas não usa nenhuma função dessa
biblioteca no código atual.

## Entrada e saída

A entrada contém, nesta ordem:

```text
k
n
centro_inicial_0_x centro_inicial_0_y centro_inicial_0_z
... (k linhas de centros)
ponto_0_x ponto_0_y ponto_0_z
... (n linhas de pontos)
```

`k` é o número de grupos e `n` é o número de pontos. Espaços ou quebras de
linha servem como separadores para `scanf`. A saída normal tem `k` linhas,
uma por centro final, com três coordenadas formatadas com duas casas decimais.
Se `DEBUG` for definido na compilação, o programa também imprime cada ponto e
o índice do grupo ao qual foi atribuído.
Ao final, imprime `Tempo sequencial: ... ms`. A medição usa `gettimeofday` e
cobre o cálculo do K-means, sem a leitura da entrada nem a impressão da saída.

Exemplo pequeno, com todos os centros permanecendo ocupados:

```text
2
4
0 0 0
10 0 0
0 0 0
2 0 0
9 0 0
11 0 0
```

Os dois primeiros pontos ficam no grupo 0 e os dois últimos no grupo 1.
As médias finais são `(1, 0, 0)` e `(10, 0, 0)`.

Para executar esse exemplo, salve o bloco de entrada em `input.txt`, compile
com `make` e rode `make run`; o resultado será escrito em `output.txt`.

## Dados em memória

`DIM` vale 3. Em vez de matrizes, `x`, `mean` e `sum` são vetores lineares:

| Vetor | Tamanho | Significado de uma posição |
| --- | ---: | --- |
| `x` | `3*n` doubles | `x[i*DIM+j]`: coordenada `j` do ponto `i`. |
| `mean` | `3*k` doubles | `mean[c*DIM+j]`: coordenada `j` do centro `c`. |
| `sum` | `3*k` doubles | Soma da coordenada `j` dos pontos atribuídos a `c` na iteração. |
| `cluster` | `n` ints | Índice do grupo atual de cada ponto. |
| `count` | `k` ints | Número de pontos de cada grupo na iteração. |

O vetor `cluster` começa inteiro em zero. Os centros iniciais são lidos antes
dos pontos. `flips` conta quantos pontos trocaram de grupo na passagem atual;
ele começa em `n` para garantir a primeira iteração quando `n > 0`.

## Uma iteração do laço `while`

1. **Zerar acumuladores:** `count[c] = 0` e `sum[c,j] = 0` para cada grupo.
2. **Atribuir pontos:** para cada ponto `i`, calcular sua distância quadrática
   a todos os centros. Para o centro `c`, a distância é
   `Σ_j (x[i,j] - mean[c,j])²`. A raiz quadrada não é necessária para comparar
   distâncias. `dmin = -1` indica que ainda não foi escolhido um centro.
   Como a comparação usa `<`, um empate conserva o centro de menor índice.
3. **Contar mudanças:** se o centro escolhido difere de `cluster[i]`, atualizar
   `cluster[i]` e incrementar `flips`. Se o índice não muda, o valor antigo
   permanece no vetor.
4. **Somar pontos por grupo:** percorrer novamente os pontos; incrementar
   `count[cluster[i]]` e adicionar suas três coordenadas a `sum` do grupo.
5. **Recalcular centros:** fazer `mean[c,j] = sum[c,j] / count[c]`.
6. **Decidir se continua:** o `while` repete se `flips > 0`. Mesmo quando
   `flips` chega a zero, os passos de soma e média daquela iteração ainda são
   executados antes do teste do laço.

Depois do laço, o programa imprime os centros. Com `DEBUG`, imprime também
os pontos e seus grupos.

## Exemplo de passagem

No exemplo da entrada acima, as distâncias no eixo X fazem os pontos `0` e
`2` escolherem o centro 0, e `9` e `11` escolherem o centro 1. Como `cluster`
começou em zero, `flips` vale 2 na primeira passagem. A soma do grupo 0 é
`(2,0,0)` e sua contagem é 2; a do grupo 1 é `(20,0,0)` com contagem 2. Os
centros passam a `(1,0,0)` e `(10,0,0)`. Na segunda passagem nenhuma atribuição
muda (`flips = 0`), os centros são recalculados com os mesmos valores e o laço
termina.

## Pontos para estudar antes de paralelizar

- A comparação de um ponto com os `k` centros é independente das comparações
  dos outros pontos **dentro da mesma iteração**. Cada trabalhador pode gravar
  somente `cluster[i]` dos pontos que lhe pertencem.
- `flips` é compartilhado: incrementos simultâneos exigem uma redução ou
  contadores locais combinados ao fim da atribuição.
- A soma e a contagem por grupo também são compartilhadas. Atualizações
  diretas por vários trabalhadores causariam corridas de dados; uma opção é
  usar `sum` e `count` locais por trabalhador e reduzi-los depois.
- Todos precisam terminar de atribuir pontos antes da soma; e a redução de
  somas/contagens precisa terminar antes de atualizar `mean`. A próxima
  atribuição só pode usar os centros já atualizados.
- Alterar a ordem das somas de ponto flutuante pode causar pequenas diferenças
  numéricas em uma implementação paralela, inclusive perto de empates.
- Por iteração, o custo dominante é comparar `n` pontos com `k` centros:
  `O(n*k*DIM)`. A memória usada pelos vetores principais é `O(n*DIM+k*DIM+n+k)`.

## Limites e problemas da implementação atual

- Se algum grupo ficar vazio, `count[c]` será zero e o cálculo de sua média
  dividirá por zero. O código não define uma política para grupo vazio.
- O programa não valida `k`, `n`, o sucesso de `scanf` ou de `malloc`. Entradas
  inválidas e falhas de alocação podem causar comportamento indefinido.
- `cluster` começa em zero; por isso `flips` na primeira passagem não é o
  número de pontos que mudaram de um agrupamento calculado anteriormente.
- Não há limite de iterações nem verificação de deslocamento dos centros.
- A memória alocada não é liberada explicitamente antes do fim do processo.
- `geninput.py` usa `print` de Python 2 e não roda diretamente com Python 3.
- O alvo `run` do `Makefile` espera `input.txt` e grava `output.txt`; esses
  arquivos não vêm no repositório.

Esses pontos descrevem a base sequencial. Uma política para grupos vazios e
critérios de comparação de resultados devem ser decididos antes de medir a
correção e o desempenho de uma versão paralela.
