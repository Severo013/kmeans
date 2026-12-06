"""Executa a copia Python 3 do gerador fornecido, com semente reproduzivel."""
import argparse
import contextlib
from pathlib import Path
import random
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261206

def generate(destination, k=50, n=1000000, seed=SEED):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    original_argv = sys.argv[:]
    random.seed(seed)
    try:
        sys.argv = [str(ROOT/'scripts/geninput_python3.py'), str(k), str(n)]
        # CRLF explicito reproduz os mesmos bytes do arquivo gerado no Windows.
        with destination.open('w', encoding='ascii', newline='\r\n') as f:
            with contextlib.redirect_stdout(f):
                runpy.run_path(sys.argv[0], run_name='__main__')
    finally:
        sys.argv = original_argv

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--saida', type=Path, default=ROOT/'entradas/entrada_k50_n1000000.txt')
    parser.add_argument('--k', type=int, default=50)
    parser.add_argument('--n', type=int, default=1000000)
    parser.add_argument('--seed', type=int, default=SEED)
    args = parser.parse_args()
    generate(args.saida, args.k, args.n, args.seed)
    print('Entrada gerada em', args.saida)
