"""Graficos estaticos com ReportLab. PNG usa pdftoppm; SVG e sempre produzido."""
import csv
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, Line, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.graphics import renderPDF, renderSVG
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'resultados/graficos'
DEST.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader((ROOT/'resultados/resumo.csv').open(encoding='utf-8-sig')))
seq = next(r for r in rows if r['variante']=='sequencial')
parallel = sorted([r for r in rows if r['variante']=='fused'], key=lambda r:int(r['threads']))
threads = [int(r['threads']) for r in parallel]
blue = colors.HexColor('#176B9A')
orange = colors.HexColor('#C35B24')
ink = colors.HexColor('#193347')
grid = colors.HexColor('#D9E2E9')

def chart(filename, title, ylabel, values, ideal, ylim, step, errors=None, comparison='Ideal'):
    d = Drawing(720, 380)
    d.add(String(42, 349, title, fontName='Helvetica-Bold', fontSize=17, fillColor=ink))
    d.add(String(42, 328, 'K-means 3D | 1.000.000 pontos | 50 grupos | media de 5 execucoes', fontSize=10, fillColor=ink))
    lp = LinePlot()
    lp.x, lp.y, lp.width, lp.height = 80, 91, 590, 211
    lp.data = [list(zip(threads, values)), ideal]
    lp.xValueAxis.valueMin, lp.xValueAxis.valueMax = 0, 13
    lp.xValueAxis.valueSteps = threads
    lp.xValueAxis.labels.fontName = 'Helvetica'
    lp.xValueAxis.labels.fontSize = 10
    lp.yValueAxis.valueMin, lp.yValueAxis.valueMax = 0, ylim
    lp.yValueAxis.valueSteps = list(range(0, int(ylim)+1, step))
    lp.yValueAxis.labels.fontSize = 10
    lp.yValueAxis.visibleGrid = True
    lp.yValueAxis.gridStrokeColor = grid
    lp.yValueAxis.gridStrokeWidth = 0.6
    lp.lines[0].strokeColor, lp.lines[0].strokeWidth = blue, 2.5
    lp.lines[0].symbol = makeMarker('FilledCircle')
    lp.lines[0].symbol.size = 6
    lp.lines[1].strokeColor, lp.lines[1].strokeWidth = orange, 1.4
    lp.lines[1].strokeDashArray = [5, 4]
    d.add(lp)
    d.add(String(72, 308, ylabel, fontSize=10, fillColor=ink))
    d.add(String(315, 57, 'Numero de threads OpenMP', fontSize=11, fillColor=ink))
    if errors:
        for t, mean, error in zip(threads, values, errors):
            x = 80+590*t/13
            low, high = 91+211*(mean-error)/ylim, 91+211*(mean+error)/ylim
            d.add(Line(x, low, x, high, strokeColor=blue, strokeWidth=1))
            d.add(Line(x-4, low, x+4, low, strokeColor=blue))
            d.add(Line(x-4, high, x+4, high, strokeColor=blue))
    d.add(Line(80, 32, 106, 32, strokeColor=blue, strokeWidth=2.5))
    d.add(String(114, 28, 'Fused (media)', fontSize=10, fillColor=ink))
    d.add(Line(260, 32, 286, 32, strokeColor=orange, strokeWidth=1.4, strokeDashArray=[5,4]))
    d.add(String(294, 28, comparison, fontSize=10, fillColor=ink))
    if errors:
        d.add(String(445, 28, 'Barras: +/- 1 desvio padrao amostral', fontSize=9, fillColor=ink))
    renderSVG.drawToFile(d, str(DEST/(filename+'.svg')))
    with tempfile.TemporaryDirectory(prefix='kmeans-graficos-') as temporary:
        pdf = Path(temporary)/(filename+'.pdf')
        renderPDF.drawToFile(d, str(pdf))
        if shutil.which('pdftoppm'):
            subprocess.run(['pdftoppm', '-singlefile', '-r', '160', '-png', str(pdf), str(DEST/filename)], check=True, capture_output=True)

means = [float(r['media_s']) for r in parallel]
deviations = [float(r['desvio_padrao_amostral_s']) for r in parallel]
baseline = float(seq['media_s'])
ylim = math.ceil(max([baseline]+[m+s for m,s in zip(means,deviations)])/10)*10
chart('tempo', 'Tempo de calculo por numero de threads', 'Tempo (segundos)', means,
      [(0,baseline),(13,baseline)], ylim, 10, deviations, 'Sequencial (media)')
chart('speedup', 'Speedup em relacao ao sequencial', 'Speedup (vezes)',
      [float(r['speedup']) for r in parallel], [(0,0),(13,13)], 14, 2)
chart('eficiencia', 'Eficiencia por numero de threads', 'Eficiencia (%)',
      [float(r['eficiencia_pct']) for r in parallel], [(0,100),(13,100)], 120, 20, comparison='Ideal: 100%')
print('Graficos SVG e PNG (se Poppler disponivel) criados em', DEST)
