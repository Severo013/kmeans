# Paralelização do K-means com OpenMP

Trabalho de Introdução à Programação Paralela e Distribuída. Testes realizados em 06/12/2026.

## O problema

Usamos o K-means do problema D da Maratona de Programação Paralela de 2017. O programa recebe os centros iniciais e uma lista de pontos em três dimensões. Cada ponto é associado ao centro mais próximo. Depois, os centros são recalculados pela média dos pontos de cada grupo. O processo se repete até nenhum ponto mudar de grupo.

A parte mais custosa do [código sequencial](mpp_ref/kmeans.c) é procurar o centro mais próximo de cada ponto. Em cada iteração, são feitas `n × k` comparações. Para um milhão de pontos e 50 centros, isso representa 50 milhões de comparações por iteração. Considerando `I` iterações, o custo total é `O(I × n × k)`. A soma dos pontos custa `O(n)` e o recálculo dos centros custa `O(k)` por iteração.

O código compara distâncias ao quadrado, dispensando a raiz quadrada. Em caso de empate, escolhe o centro de menor índice. Se um grupo ficar vazio, mantém seu centro anterior. O resultado depende dos centros iniciais e não há garantia de encontrar o melhor agrupamento global.

## O que foi paralelizado

Dividimos os pontos entre as threads usando OpenMP. Dentro de uma mesma iteração, um ponto pode ser comparado aos centros sem depender do resultado dos outros. O [código paralelo](openmp/kmeans.c) permite escolher três modos:

| Modo | Funcionamento |
| --- | --- |
| `assign-only` | Paraleliza a atribuição dos pontos. A soma e a contagem continuam sequenciais. |
| `separate` | Usa um laço paralelo para atribuir os pontos e outro para somar e contar. É o modo padrão. |
| `fused` | Faz a atribuição, a soma e a contagem no mesmo laço paralelo. |

O teste principal deste relatório usa `fused`. Assim que uma thread escolhe o grupo de um ponto, ela já acumula sua contribuição. Isso evita uma segunda passagem pelos pontos e uma região paralela por iteração, em comparação com `separate`.

```c
#pragma omp parallel for schedule(static) reduction(+:flips, count[:k], sum[:DIM*k])
```

Usamos `schedule(static)` porque todos os pontos são comparados à mesma quantidade de centros. Os blocos de pontos têm tamanhos semelhantes, o que ajuda a distribuir o trabalho de forma equilibrada.

Cada thread escreve apenas nas posições de `cluster` dos pontos que recebeu. Já `flips`, `count` e `sum` usam redução: as threads acumulam valores privados, que são combinados ao final. A sincronização garante que essa etapa termine antes de atualizar os centros. O recálculo dos centros continua sequencial.

## Como fizemos os testes

### Computador e compilação

| Item | Configuração |
| --- | --- |
| Processador | Intel Core i5-11400H, frequência nominal de 2,70 GHz |
| Núcleos físicos / processadores lógicos | 6 / 12 |
| Memória detectada | 15,77 GiB |
| Sistema | Windows 11, build 26300, 64 bits |
| Compilador | GCC 16.2.0, w64devkit, alvo `x86_64-w64-mingw32` |
| Flags | `-O3` nas duas versões e `-fopenmp` no paralelo, sem `DEBUG` |
| Threads testadas | 1, 2, 4, 8 e 12 |

Mantivemos `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=FALSE` e `OMP_PLACES` não definido. O runtime usado no Windows informou que não suporta afinidade, por isso não fixamos as threads nos núcleos. Os testes foram feitos no computador em uso normal, com outros aplicativos abertos e sem controlar frequência, temperatura ou modo de energia.

### Entrada e repetições

O [gerador do repositório](mpp_ref/geninput.py) indica **50 grupos e um milhão de pontos** para a competição. Adotamos esses valores. As coordenadas dos centros iniciais e dos pontos são geradas de forma uniforme entre −100 e 100.

Como o gerador usa Python 2, fizemos uma [cópia para Python 3](scripts/geninput_python3.py), mudando somente a sintaxe de `print`. Fixamos a semente `20261206` para poder gerar os mesmos dados novamente. O arquivo foi gerado uma vez e usado em todas as execuções. A semente, o formato e o hash do arquivo estão em [entrada.json](resultados/entrada.json).

Executamos o sequencial cinco vezes e o `fused` cinco vezes com cada quantidade de threads, totalizando **30 medições**. As primeiras 11 foram feitas manualmente no terminal; as outras 19 foram coletadas por script, no mesmo computador e com os mesmos executáveis. A origem e a ordem de cada medição estão nos [dados brutos](resultados/tempos_brutos.csv).

O tempo impresso pelos programas mede apenas o laço de cálculo, sem a leitura da entrada, a alocação inicial ou a impressão dos centros. Não fizemos aquecimento separado nesta coleta. Os ensaios anteriores ficaram fora dessas médias.

Calculamos a média das cinco execuções e o desvio padrão amostral, com divisor `5−1`. O speedup e a eficiência foram calculados assim:

```text
speedup = tempo médio sequencial / tempo médio paralelo
eficiência (%) = 100 × speedup / número de threads
```

### Conferência da saída

Primeiro conferimos o exemplo do enunciado, com três grupos e nove pontos, contra a saída esperada. Depois executamos o código original do Mackenzie com a entrada grande e comparamos seus 50 centros aos das versões do grupo. Todas as 30 execuções produziram os mesmos valores nas duas casas decimais impressas.

O sequencial do grupo já tinha duas diferenças em relação ao original: a medição de tempo e o tratamento de grupos vazios. Usamos seu tempo interno como referência de desempenho. O original foi usado para conferir os centros, pois não imprime esse tempo.

## Resultados

Cada linha reúne cinco execuções. Os tempos e os desvios padrão estão em segundos.

| Versão | Threads | Média (s) | Desvio padrão (s) | Speedup | Eficiência (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sequencial | 1 | 42,852 | 1,515 | 1,00 | 100,0 |
| OpenMP fused | 1 | 43,925 | 0,584 | 0,98 | 97,6 |
| OpenMP fused | 2 | 23,155 | 1,639 | 1,85 | 92,5 |
| OpenMP fused | 4 | 13,684 | 1,382 | 3,13 | 78,3 |
| OpenMP fused | 8 | 9,528 | 0,263 | 4,50 | 56,2 |
| OpenMP fused | 12 | 9,044 | 0,735 | 4,74 | 39,5 |

![Tempo médio do cálculo, com barras de desvio padrão](resultados/graficos/tempo.png)

![Speedup em relação ao sequencial](resultados/graficos/speedup.png)

![Eficiência por número de threads](resultados/graficos/eficiencia.png)

As barras do primeiro gráfico mostram um desvio padrão acima e abaixo da média. Os valores sem arredondamento estão no [resumo em CSV](resultados/resumo.csv), e as cinco amostras de cada configuração estão na [tabela de tempos individuais](resultados/TEMPOS_POR_EXECUCAO.md).

## Discussão

Com quatro threads, o tempo médio caiu de **42,852 s para 13,684 s**, uma redução de **68,1%**. O speedup foi de **3,13×**, com eficiência de **78,3%**. A menor média foi obtida com 12 threads: **9,044 s**, equivalente a **4,74× de speedup**.

Com uma thread, o `fused` levou 43,925 s, um pouco mais que o sequencial. Mesmo com uma única thread, essa versão ainda executa o laço fundido e os mecanismos do OpenMP. Por isso, ela não é idêntica ao sequencial.

O ganho ficou menor ao passar de oito para doze threads: o tempo caiu de 9,528 s para 9,044 s, cerca de 5,1%. A diferença precisa ser lida junto aos desvios padrão. Cinco amostras não sustentam uma afirmação de que uma configuração sempre será melhor. Além disso, o computador tem seis núcleos físicos; os processadores lógicos compartilham recursos desses núcleos.

A Lei de Amdahl ajuda a entender por que o ganho não acompanha o número de threads. No modelo ideal, `S(p)=1/(f+(1−f)/p)`, em que `f` é a parte sequencial. Neste código, a atualização dos centros continua sequencial. Também há o custo de combinar as reduções e sincronizar as threads a cada iteração. Não medimos cada etapa separadamente, então não podemos apontar quanto cada uma contribuiu para o tempo total.

Os tempos variaram durante a coleta. No sequencial, por exemplo, a primeira execução levou 44,383 s e a última, 40,915 s. Não medimos a causa dessa diferença. Como o sequencial foi coletado antes das configurações automáticas restantes, mudanças de carga ou frequência entre os lotes podem influenciar a comparação.

O teste principal usa uma única entrada e uma semente. Também comparamos a saída arredondada, sem verificar todas as atribuições dos pontos na entrada grande. Assim, os ganhos apresentados correspondem às condições deste experimento.

Fizemos ainda [testes complementares](resultados/TESTES_COMPLEMENTARES.md) com outros tamanhos e com os três modos. Eles estão separados do resultado principal. Nesses testes, o modo mais rápido variou conforme a entrada, portanto não concluímos que `fused` sempre será a melhor opção.

Com isso, vimos que, entre as configurações testadas, o modo fused com **12 threads** apresentou o menor tempo médio: **9,04 segundos**, contra 42,85 segundos do sequencial. Isso representa uma aceleração de aproximadamente **4,74 vezes**.

Portanto, a paralelização trouxe ganho de desempenho para essa entrada de um milhão de pontos e 50 grupos, mantendo os mesmos centros impressos. Porém, o ganho não cresceu proporcionalmente ao número de threads, devido à parte sequencial e aos custos de sincronização e redução. Então podemos dizer que a configuração com **8 threads** se torna mais indicada para devido ao custo beneficio.

## Como compilar e executar

Os comandos abaixo devem ser executados na raiz do projeto. São necessários GCC com suporte a OpenMP e Python 3 para os scripts.

Os Makefiles fornecidos podem ser usados com:

```sh
make -C mpp_ref
make -C openmp
```

No PowerShell, também é possível compilar e rodar diretamente:

```powershell
New-Item -ItemType Directory -Force bin | Out-Null
gcc -O3 mpp_ref/kmeans.c -lm -o bin/sequencial.exe
gcc -O3 -fopenmp openmp/kmeans.c -o bin/fused.exe
cmd /c "bin\sequencial.exe < entradas\entrada_k50_n1000000.txt"
$env:OMP_NUM_THREADS = "4"
$env:OMP_DYNAMIC = "FALSE"
$env:OMP_PROC_BIND = "FALSE"
$env:OMP_PLACES = $null
cmd /c "bin\fused.exe --mode=fused < entradas\entrada_k50_n1000000.txt"
```

Para conferir o exemplo do PDF ou repetir o benchmark:

```sh
python scripts/benchmark.py --validar-exemplo
python scripts/benchmark.py
```

O script salva cada nova coleta em `resultados/reexecucao-*`, preservando os dados desta entrega. Para gerar a entrada novamente, use `python scripts/gerar_entrada.py`. O script de reprodução alterna todas as configurações por rodada; a coleta deste relatório foi feita nas duas etapas descritas anteriormente.

Os gráficos já estão incluídos. Para gerá-los novamente, instale as dependências com `python -m pip install -r scripts/requirements-graficos.txt` e execute `python scripts/gerar_graficos.py`. A geração de PNG também precisa do comando `pdftoppm`, do Poppler, no PATH.

## Divisão do trabalho

- **Gabriel dos Santos Severo:** implementação dos modos OpenMP, fusão dos laços, medição de tempo e tratamento de grupos vazios.
- **Otto Jacometo:** organização do repositório e documentação. Na apresentação, fica responsável pelo algoritmo sequencial e pela explicação da decomposição do trabalho.
- **Marcus Vinicius de Oliveira Silva:** execução manual e conferência dos testes, acompanhamento da coleta e estudo da metodologia e das métricas de desempenho.
- **Victor Mariano Rocha:** ficou responsável pela revisão dos gráficos, da discussão dos resultados e das limitações para a arguição.

## Referências e arquivos dos testes

- [Enunciado original, problema D, páginas 10 e 11 do PDF](mpp_ref/problemset.pdf).
- [Código original do Mackenzie](https://github.com/hpc-fci-mackenzie/mpp/blob/master/17/kmeans.zip).
- [Versão do repositório do grupo usada nos testes](https://github.com/Severo013/kmeans/tree/570d9068b4c63164c54220fcbda1fa23539e9cbd).
- OpenMP 5.2: [reduction](https://www.openmp.org/spec-html/5.2/openmpsu52.html) e [schedule](https://www.openmp.org/wp-content/uploads/OpenMP-API-Specification-5-2.pdf#page=272).
- Amdahl, G. M. (1967). [Validity of the single processor approach to achieving large scale computing capabilities](https://doi.org/10.1145/1465482.1465560).
- [Ambiente e ordem da coleta](resultados/ambiente.json), [tempos brutos](resultados/tempos_brutos.csv) e [resumo](resultados/resumo.csv).
- [Registro dos prompts e do apoio aos testes e ao relatório](docs/PROMPTS.md).
