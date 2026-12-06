# Projeto 'Introdução à Programação Paralela e Distribuída'

## ORGANIZAÇÃO

```
.
├── docs/
│   ├── GUIA_KMEANS.md
│   ├── kmeans_comentado.c
│   └── PROMPTS.md
├── mpp_ref/
│   ├── D
│   ├── geninput.py
│   ├── kmeans.c
│   ├── Makefile
│   └── problemset.pdf
├── openmp/
│   ├── kmeans.c
│   └── Makefile
└── README.md
```

## NOSSO PROBLEMA - K-MEANS

- Baseado no problema D de `mpp_ref/problemset.pdf`
- Problema e explicação: `docs/GUIA_KMEANS.md`

## Executar a versão OpenMP

Com GCC e Make, compile e execute a partir da raiz do repositório. Use um
arquivo no mesmo formato de entrada da versão sequencial.

```bash
make -C openmp
OMP_NUM_THREADS=4 ./openmp/kmeans --mode=fused < input.txt
```

`OMP_NUM_THREADS` define o número de threads solicitado para a execução.
Use `--mode` para escolher a variante.

| Modo | Atribuição, soma e contagem |
| --- | --- |
| `--mode=assign-only` | Atribuição em paralelo, seguida de soma e contagem sequenciais. |
| `--mode=separate` | Um laço paralelo para a atribuição e outro para a soma e a contagem. É o padrão. |
| `--mode=fused` | Um único laço paralelo atribui, soma e conta os pontos. |

Em todos os modos, o programa recalcula os centros em sequência depois de
combinar as somas e contagens. A última linha informa o tempo do laço principal
em milissegundos.

Para imprimir também o grupo de cada ponto, recompile com `DEBUG`.

```bash
make -C openmp clean
make -C openmp DEBUG=-DDEBUG
```

## PROMPTS UTILIZADOS

- Ver em `docs/PROMPTS.md`

## MEMBROS

- Gabriel dos Santos Severo
- Marcus Vinicius de Oliveira Silva
- Otto Jacometo
- Victor Mariano Rocha
