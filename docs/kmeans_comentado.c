#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <sys/time.h>
// Cada ponto e centro tem tres coordenadas (x, y, z).
#define DIM 3
int main(void) {
	int i, j, k, n, c;
	double dmin, dx;
	double *x, *mean, *sum;
	int *cluster, *count, color;
	int flips;
	struct timeval start, stop;
	// Entrada: k, n, depois k centros iniciais e n pontos.
	scanf("%d", &k);
	scanf("%d", &n);
	// Matrizes lineares: [linha][coluna] fica em linha*DIM+coluna.
	x = (double *)malloc(sizeof(double)*DIM*n);
	mean = (double *)malloc(sizeof(double)*DIM*k);
	sum= (double *)malloc(sizeof(double)*DIM*k);
	cluster = (int *)malloc(sizeof(int)*n);
	count = (int *)malloc(sizeof(int)*k);
	// Todos os pontos comecam atribuidos ao grupo zero.
	for (i = 0; i<n; i++) 
		cluster[i] = 0;
	for (i = 0; i<k; i++)
		scanf("%lf %lf %lf", mean+i*DIM, mean+i*DIM+1, mean+i*DIM+2);
	for (i = 0; i<n; i++)
		scanf("%lf %lf %lf", x+i*DIM, x+i*DIM+1, x+i*DIM+2);
	// Mede apenas o calculo, sem incluir leitura ou impressao.
	gettimeofday(&start, NULL);
	// Garante a primeira passagem quando n > 0.
	flips = n;
	while (flips>0) {
		flips = 0;
		// Zera somas e contagens usadas nesta passagem.
		for (j = 0; j < k; j++) {
			count[j] = 0; 
			for (i = 0; i < DIM; i++) 
				sum[j*DIM+i] = 0.0;
		}
		// Escolhe o centro mais proximo para cada ponto.
		// Distancias quadradas bastam; empates favorecem o menor indice.
		for (i = 0; i < n; i++) {
			dmin = -1; color = cluster[i];
			for (c = 0; c < k; c++) {
				dx = 0.0;
				for (j = 0; j < DIM; j++) 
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

	    // Acumula contagem e soma das coordenadas de cada grupo.
	    for (i = 0; i < n; i++) {
			count[cluster[i]]++;
			for (j = 0; j < DIM; j++) 
				sum[cluster[i]*DIM+j] += x[i*DIM+j];
		}
		// Calcula a media dos grupos com pontos.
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
	// Imprime os centros depois que nenhuma atribuicao muda.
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
	printf("Tempo sequencial: %.3f ms\n", tempo);
	return(0);
}
