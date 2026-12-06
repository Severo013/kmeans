"""Reproduz a comparacao sequencial x fused; requer Python 3 e GCC no PATH."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import random
import re
import statistics
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SHA256 = '0f6a8dca49471223fe1d123045f6b2d4e02c13cc7d2eb311bc550577f355cabd'

def csv_save(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def centers(text):
    return [tuple(map(float, line.split())) for line in text.splitlines()
            if line.strip() and not line.startswith('Tempo ')]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--entrada', type=Path, default=ROOT/'entradas/entrada_k50_n1000000.txt')
    parser.add_argument('--threads', type=int, nargs='+', default=[1, 2, 4, 8, 12])
    parser.add_argument('--repeticoes', type=int, default=5)
    parser.add_argument('--validar-exemplo', action='store_true')
    args = parser.parse_args()
    if args.repeticoes < 1 or any(t < 1 for t in args.threads):
        parser.error('Repeticoes e threads devem ser positivos.')
    folder = ROOT/'resultados'/('reexecucao-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    folder.mkdir(parents=True)
    (folder/'saidas').mkdir()
    (ROOT/'bin').mkdir(exist_ok=True)
    suffix = '.exe' if os.name == 'nt' else ''
    bins = {}
    compile_log = []
    for name, subdir, flags in [('sequencial', 'mpp_ref', ['-O3']), ('fused', 'openmp', ['-O3', '-fopenmp'])]:
        exe = ROOT/'bin'/(name+suffix)
        cmd = ['gcc', *flags, str(ROOT/subdir/'kmeans.c'), '-lm', '-o', str(exe)]
        subprocess.run(cmd, check=True)
        compile_log.append(subprocess.list2cmdline(cmd))
        bins[name] = exe
    (folder/'compilacao.txt').write_text('\n'.join(compile_log), encoding='utf-8')

    def run(name, threads, source, label):
        env = dict(os.environ, OMP_NUM_THREADS=str(threads), OMP_DYNAMIC='FALSE', OMP_PROC_BIND='FALSE')
        env.pop('OMP_PLACES', None)
        cmd = [str(bins[name])] + (['--mode=fused'] if name == 'fused' else [])
        print('Executando', label, flush=True)
        start = time.perf_counter()
        with source.open('rb') as f:
            result = subprocess.run(cmd, stdin=f, capture_output=True, env=env, timeout=1200)
        wall = 1000*(time.perf_counter()-start)
        text = result.stdout.decode('utf-8', errors='replace')
        stderr = result.stderr.decode('utf-8', errors='replace')
        (folder/'saidas'/(label+'.stdout.txt')).write_text(text, encoding='utf-8')
        (folder/'saidas'/(label+'.stderr.txt')).write_text(stderr, encoding='utf-8')
        if result.returncode:
            raise RuntimeError(f'{label}: codigo {result.returncode}; {stderr}')
        match = re.search(r'Tempo (?:sequencial|OpenMP):\s*([\d.]+) ms', text)
        if not match:
            raise RuntimeError('Tempo ausente: '+label)
        return float(match[1]), wall, centers(text)

    expected = centers((ROOT/'entradas/saida_esperada_pdf.txt').read_text())
    for name in bins:
        _, _, actual = run(name, 1, ROOT/'entradas/exemplo_pdf.txt', 'exemplo_'+name)
        if actual != expected:
            raise RuntimeError('Divergencia no exemplo do enunciado: '+name)
    if args.validar_exemplo:
        print('Exemplo do PDF validado nas duas versoes. Fontes preservados. Saidas em', folder)
        return
    if not args.entrada.exists():
        from gerar_entrada import generate
        generate(args.entrada)
    sha = hashlib.sha256(args.entrada.read_bytes()).hexdigest()
    if args.entrada.resolve() == (ROOT/'entradas/entrada_k50_n1000000.txt').resolve() and sha != EXPECTED_SHA256:
        raise RuntimeError('O hash da entrada principal difere do arquivo usado no relatorio.')
    rows, reference = [], None
    order = random.Random(20261206)
    configs = [('sequencial', 1)] + [('fused', t) for t in dict.fromkeys(args.threads)]
    for rep in range(1, args.repeticoes+1):
        schedule = list(configs)
        order.shuffle(schedule)
        for name, t in schedule:
            ms, wall, output = run(name, t, args.entrada, f'{name}_{t}_r{rep}')
            if reference is None:
                reference = output
            if output != reference:
                raise RuntimeError(f'Centroides diferentes: {name}, {t} threads, rodada {rep}')
            rows.append({'variante':name, 'threads':t, 'repeticao':rep, 'tempo_ms':ms,
                         'tempo_processo_ms':wall, 'centroides_iguais':True})
            csv_save(folder/'tempos_brutos.csv', rows)
            print(f'{name}, {t} thread(s), rodada {rep}: {ms:.3f} ms', flush=True)
    baseline = statistics.mean(r['tempo_ms'] for r in rows if r['variante']=='sequencial')
    summary = []
    for name, t in configs:
        values = [r['tempo_ms'] for r in rows if r['variante']==name and r['threads']==t]
        mean = statistics.mean(values)
        summary.append({'variante':name, 'threads':t, 'execucoes':len(values), 'media_ms':mean,
                        'desvio_padrao_amostral_ms':statistics.stdev(values) if len(values)>1 else '',
                        'speedup':baseline/mean, 'eficiencia_pct':100*baseline/mean/t})
    csv_save(folder/'resumo.csv', summary)
    (folder/'metodologia.json').write_text(json.dumps({'entrada_sha256':sha,
        'repeticoes':args.repeticoes, 'omp_dynamic':'FALSE', 'omp_proc_bind':'FALSE',
        'omp_places':'nao definido', 'aquecimento_separado':False,
        'medicao':'tempo interno do calculo; exclui entrada e saida',
        'ordem':'configuracoes embaralhadas em cada rodada; semente 20261206'}, indent=2), encoding='utf-8')
    print('Benchmark concluido. Resultados preservados em', folder)

if __name__ == '__main__':
    main()
