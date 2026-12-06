# Handover — K-means com OpenMP

**Objetivo da próxima dupla:** terminar os benchmarks e escrever o relatório do trabalho de Introdução à Programação Paralela e Distribuída. As variantes já estão implementadas. O relatório deve explicar **em quais entradas e configurações cada variante compensa**, com números que o grupo possa reproduzir.

## Checklist da entrega no GitHub

- Código sequencial em `mpp_ref/` e código paralelizado pelo grupo em `openmp/`.
- Instruções de compilação e execução no README, com os Makefiles das duas versões.
- Relatório final em Markdown. Pode ficar no README ou em um arquivo Markdown com link no README. Confiram se as tabelas e os gráficos aparecem no GitHub.

## Comece aqui

| Arquivo | O que procurar |
| --- | --- |
| [README.md](../README.md) | Como compilar, executar e escolher um modo. |
| [mpp_ref/kmeans.c](../mpp_ref/kmeans.c) | Implementação sequencial usada como referência. |
| [openmp/kmeans.c](../openmp/kmeans.c) | Implementação paralela com os três modos no mesmo executável. |
| [GUIA_KMEANS.md](GUIA_KMEANS.md) | Explicação detalhada dos vetores, dos laços e de um exemplo pequeno. |
| [problemset.pdf](../mpp_ref/problemset.pdf) | Enunciado original, problema D. Confiram as exigências antes de fechar o relatório. |
| [AGENTS.md](../AGENTS.md) | Regras do projeto para contribuições e comparações. |
| [PROGRESSO.md](PROGRESSO.md) e [PROMPTS.md](PROMPTS.md) | Histórico do trabalho e dos prompts usados. |

**Para quem usar um agente de IA:** peça para ele ler este arquivo, o `AGENTS.md` e os dois programas em C. Peça que explique em português o ciclo do algoritmo e acompanhe vocês numa execução pequena. Depois, passem ao agente as entradas e configurações que escolherem e peçam que registre as medições desse ambiente. O trabalho restante é validar, medir e escrever o relatório. Novas variantes e instrumentação por etapa são opcionais.

## O algoritmo em linguagem natural

O K-means agrupa `n` pontos em até `k` grupos ocupados. Aqui cada ponto tem três coordenadas. O arquivo de entrada fornece `k`, `n`, os `k` centróides iniciais e, por último, os `n` pontos. Um **centróide** é a posição que representa o centro do grupo.

1. **Atribuir.** Para cada ponto, comparar a distância quadrática aos `k` centróides e escolher o mais próximo. Usar o quadrado dispensa a raiz durante a comparação. Em empate, fica o grupo de menor índice.
2. **Somar e contar.** Para cada grupo, acumular a soma das três coordenadas em `sum` e o número de pontos em `count`. O vetor `cluster` guarda o grupo de cada ponto.
3. **Recalcular.** Dividir a soma de cada coordenada pela contagem para atualizar o centróide. Se o grupo estiver vazio, manter seu centróide anterior para evitar divisão por zero. Essa regra vale nas duas implementações e permite que um grupo vazio volte a receber pontos em outra rodada.
4. **Decidir se repete.** `flips` conta quantos pontos trocaram de grupo naquela rodada. O código encerra quando essa contagem chega a zero.

Todos os pontos de uma rodada usam **os mesmos centróides**. Uma thread pode somar um ponto assim que escolhe seu grupo, mas os centróides só podem ser atualizados quando a rodada inteira tiver terminado.

## O que foi implementado e por quê

OpenMP permite que várias threads dividam um laço com `parallel for`. Usamos `schedule(static)` porque cada ponto executa aproximadamente o mesmo trabalho. Cada thread escreve só nas posições de `cluster` dos pontos que recebeu. A cláusula `reduction` dá a cada thread valores privados e combina as contribuições no fim do laço. Isso evita perder incrementos quando vários pontos pertencem ao mesmo grupo.

| Variante | Funcionamento e motivo para mantê-la |
| --- | --- |
| Sequencial | Executa tudo em uma thread. Serve de referência de corretude e de tempo. |
| `--mode=assign-only` | Divide a atribuição dos pontos entre threads e reduz `flips`. Soma e contagem continuam sequenciais. Isola o efeito de paralelizar a etapa que faz `n × k` comparações. |
| `--mode=separate` (padrão) | Usa um laço paralelo para atribuir e outro para somar e contar. Permite medir o efeito de paralelizar a acumulação sem fundir as etapas. |
| `--mode=fused` | Usa um único laço paralelo. Assim que escolhe o grupo, a thread acumula aquele ponto. As reduções combinam `flips`, `count` e `sum`. Isso elimina a segunda passagem pelos pontos e uma região paralela por rodada. |

No código, `nearest_center` compartilha a busca entre os modos, e `accumulate_point` atualiza uma contagem e três somas. **Todo ponto entra na média**, inclusive quando não troca de grupo. O recálculo dos centróides continua sequencial. As reduções podem mudar a ordem das somas em ponto flutuante e produzir diferenças pequenas, principalmente perto de empates.

## Primeira execução

Na raiz do repositório, com GCC e Make:

```bash
make -C mpp_ref
make -C openmp
cat > /tmp/kmeans-exemplo.txt <<'EOF'
2
4
0 0 0
10 0 0
0 0 0
2 0 0
9 0 0
11 0 0
EOF
./mpp_ref/kmeans < /tmp/kmeans-exemplo.txt
for mode in assign-only separate fused; do
    OMP_NUM_THREADS=4 ./openmp/kmeans --mode="$mode" < /tmp/kmeans-exemplo.txt
done
```

Os centróides esperados são `(1, 0, 0)` e `(10, 0, 0)`. A última linha mostra o tempo do laço principal em milissegundos, excluindo a leitura e a impressão. Para conferir os grupos de cada ponto, rode `make -C openmp clean` e depois `make -C openmp DEBUG=-DDEBUG`. A referência aceita os mesmos comandos com `mpp_ref`. Faça uma compilação limpa, sem `DEBUG`, antes de medir desempenho.

## Testes de corretude e exemplos de desempenho já observados

- Com 1, 2 e 4 threads, os três modos passaram nos casos do guia, de empate e de grupos vazios. No teste com coordenadas fracionárias, as atribuições coincidiram e os centróides impressos foram comparados com tolerância de `0,01` por coordenada.
- Com 500 mil pontos e 50 centróides, o primeiro ensaio encontrou cerca de **3,5×** de aceleração com quatro threads ao paralelizar só a atribuição. Esse número vem de um ensaio anterior. Para calcular speedup na tabela final, meçam a referência sequencial novamente no mesmo lote e na mesma máquina.
- A comparação dos três modos abaixo usou GCC 15.2 com `-O3`, Ryzen 5 5600, cinco medições por configuração após aquecimento, ordem rotativa entre os modos e `OMP_DYNAMIC=FALSE OMP_PROC_BIND=close OMP_PLACES=cores`. Todos os modos imprimiram os mesmos centróides nesses dois conjuntos.

| Pontos | Centróides | Threads | Só atribuição (ms) | Separado (ms) | Fundido (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2.000.000 | 50 | 2 | 221,871 | 217,854 | 218,776 |
| 2.000.000 | 50 | 4 | 124,352 | 117,117 | 119,462 |
| 2.000.000 | 50 | 8 | 80,754 | 71,245 | 70,385 |
| 4.000.000 | 4 | 2 | 38,881 | 39,243 | 38,124 |
| 4.000.000 | 4 | 4 | 30,855 | 24,228 | 20,860 |
| 4.000.000 | 4 | 8 | 25,941 | 21,349 | 14,211 |

Esses valores são **medianas dos ensaios anteriores**, incluídas como exemplos do que já observamos. Nesse ambiente, a fusão reduziu o tempo em 33,4% com quatro centróides e oito threads. Nos ensaios com 50 centróides, as medianas dos dois modos ficaram a até 2% de distância. Como os cenários variaram tanto `n` quanto `k`, eles não isolam o efeito de cada parâmetro. A tabela final usará as entradas, o ambiente e as medições da próxima dupla.

## Próximos passos

1. **Definir o experimento no novo ambiente.** Escolham a quantidade e as características das entradas. Meçam com 1, 2, 4 e 8 threads e com valores maiores se fizerem sentido para a máquina. Caso o ambiente limite a configuração, documentem a limitação. Façam no mínimo **cinco execuções medidas por combinação** de entrada, variante e número de threads.
2. **Verificar a corretude e medir.** Em cada comparação, usem a mesma entrada e as mesmas opções de otimização. Confiram os resultados contra a versão sequencial, excluindo a linha de tempo. Guardem os tempos individuais e, se fizerem aquecimento, registrem-no à parte. Alternar a ordem dos modos ajuda a reduzir o efeito da ordem de execução.
3. **Investigar o gargalo, se a análise exigir.** Os ensaios anteriores mediram o laço inteiro. Para localizar o custo, cronometrem atribuição, acumulação e recálculo em execuções de diagnóstico. No modo fundido, a atribuição e a acumulação podem ser medidas juntas. Guardem o número de rodadas quando ele ajudar a explicar diferenças entre entradas.
4. **Escrever o relatório com os novos resultados.** Usem o roteiro abaixo para conferir a cobertura. Comparem a fusão com `separate` quando forem discutir o efeito de juntar os laços.

### Metodologia a anotar no relatório

- **Entradas.** Registrem o **número de entradas distintas**, como foram escolhidas ou geradas, `n` e `k` de cada uma e, quando aplicável, a semente usada.
- **Execuções.** Registrem o **número de execuções medidas por configuração (mínimo de cinco)** e o total. Identifiquem variante, entrada e threads em cada medição. Contabilizem o aquecimento separadamente.
- **Ambiente e escopo.** Anotem modelo da CPU, número de núcleos, memória RAM, compilador e versão, e flags. Registrem também o commit, as configurações do OpenMP, a unidade e o trecho cronometrado.
- **Estatísticas.** Para cada combinação de entrada, variante e threads, publiquem a **média aritmética e o desvio padrão amostral** dos tempos medidos. Guardem as amostras brutas, por exemplo em CSV, para que a tabela possa ser conferida.

### Roteiro do relatório

- **Problema e análise sequencial.** Descrevam a entrada e a saída do K-means. Expliquem que a atribuição custa `O(n × k)` por rodada para pontos 3D, a acumulação percorre os `n` pontos e o recálculo percorre os `k` centróides. Tratem essa análise como expectativa de custo e indiquem o que as medições sustentam.
- **Estratégia de paralelização.** Expliquem a decomposição por pontos, o balanceamento com `schedule(static)` e a sincronização que garante a conclusão das reduções antes de atualizar os centróides. Mostrem como os três modos distribuem as etapas.
- **Resultados.** Entreguem **tabela e gráficos de tempo, speedup e eficiência** em função do número de threads. Para cada entrada, usem a média da referência sequencial na mesma máquina. Calculem `speedup = tempo médio sequencial / tempo médio paralelo` e `eficiência (%) = 100 × speedup / número de threads`.
- **Discussão e limitações.** Relatem quais variantes ganharam, perderam ou ficaram próximas em relação à dispersão. Usem a Lei de Amdahl para discutir como a parte sequencial pode limitar o ganho. Relacionem também os resultados aos gargalos e ao custo das regiões paralelas, da sincronização e das reduções, distinguindo hipóteses de medições.
