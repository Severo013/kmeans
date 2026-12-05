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
OMP_NUM_THREADS=4 ./openmp/kmeans < input.txt
```

`OMP_NUM_THREADS` define o número de threads solicitado para a execução. Nesta
versão, as threads dividem a atribuição dos pontos aos centros. As etapas de
soma, contagem e atualização dos centros rodam em sequência. A última linha da
saída informa o tempo do laço principal em milissegundos.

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
