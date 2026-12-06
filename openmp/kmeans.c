#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <sys/time.h>
#define DIM 3
int main(void) {
	int i, j, k, n;
	double *x, *mean, *sum;
	int *cluster, *count;
	int flips;
	struct timeval start, stop;
	scanf("%d", &k);
	scanf("%d", &n);
	x = (double *)malloc(sizeof(double)*DIM*n);
	mean = (double *)malloc(sizeof(double)*DIM*k);
	sum= (double *)malloc(sizeof(double)*DIM*k);
	cluster = (int *)malloc(sizeof(int)*n);
	count = (int *)malloc(sizeof(int)*k);
	for (i = 0; i<n; i++)
		cluster[i] = 0;
	for (i = 0; i<k; i++)
		scanf("%lf %lf %lf", mean+i*DIM, mean+i*DIM+1, mean+i*DIM+2);
	for (i = 0; i<n; i++)
		scanf("%lf %lf %lf", x+i*DIM, x+i*DIM+1, x+i*DIM+2);
	gettimeofday(&start, NULL);
	flips = n;
	while (flips>0) {
		flips = 0;
		for (j = 0; j < k; j++) {
			count[j] = 0;
			for (i = 0; i < DIM; i++)
				sum[j*DIM+i] = 0.0;
		}
		// Cada iteracao atualiza apenas o seu ponto. A reducao combina as trocas.
		#pragma omp parallel for schedule(static) reduction(+:flips)
		for (int i = 0; i < n; i++) {
			double dmin = -1;
			int color = cluster[i];
			for (int c = 0; c < k; c++) {
				double dx = 0.0;
				for (int j = 0; j < DIM; j++)
					dx +=  (x[i*DIM+j] - mean[c*DIM+j])*(x[i*DIM+j] - mean[c*DIM+j]);
				if (dx < dmin || dmin == -1) {
					color = c;
					dmin = dx;
				}
			}
			if (cluster[i] != color) {
				flips++;
				cluster[i] = color;
			}
		}

		// Cada thread acumula somas e contagens em vetores privados.
		#pragma omp parallel for schedule(static) reduction(+:count[:k], sum[:DIM*k])
		for (int i = 0; i < n; i++) {
			int group = cluster[i];
			count[group]++;
			for (int j = 0; j < DIM; j++)
				sum[group*DIM+j] += x[i*DIM+j];
		}
		// A reducao termina antes do recalculo dos centros.
		for (i = 0; i < k; i++) {
			// Preserva o centro anterior quando o grupo fica vazio.
			if (count[i] == 0)
				continue;
			for (j = 0; j < DIM; j++) {
				mean[i*DIM+j] = sum[i*DIM+j]/count[i];
  			}
		}
	}
	gettimeofday(&stop, NULL);
	for (i = 0; i < k; i++) {
		for (j = 0; j < DIM; j++)
			printf("%5.2f ", mean[i*DIM+j]);
		printf("\n");
	}
	#ifdef DEBUG
	for (i = 0; i < n; i++) {
		for (j = 0; j < DIM; j++)
			printf("%5.2f ", x[i*DIM+j]);
		printf("%d\n", cluster[i]);
	}
	#endif
	double tempo = (double)(stop.tv_sec - start.tv_sec) * 1000.0 +
		(double)(stop.tv_usec - start.tv_usec) / 1000.0;
	printf("Tempo OpenMP: %.3f ms\n", tempo);
	return(0);
}
