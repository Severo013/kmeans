#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <sys/time.h>
#define DIM 3

enum accumulation_mode {
	ASSIGN_ONLY,
	SEPARATE,
	FUSED
};

static inline int nearest_center(const double *point, const double *mean,
                                 int k, int previous_group) {
	double best_distance = -1.0;
	int group = previous_group;
	for (int c = 0; c < k; c++) {
		double distance = 0.0;
		for (int j = 0; j < DIM; j++) {
			double delta = point[j] - mean[c*DIM+j];
			distance += delta * delta;
		}
		if (distance < best_distance || best_distance == -1.0) {
			group = c;
			best_distance = distance;
		}
	}
	return group;
}

static inline void accumulate_point(const double *point, int group,
                                    int *count, double *sum) {
	count[group]++;
	for (int j = 0; j < DIM; j++)
		sum[group*DIM+j] += point[j];
}

int main(int argc, char *argv[]) {
	enum accumulation_mode mode = SEPARATE;
	if (argc == 2 && strcmp(argv[1], "--mode=assign-only") == 0)
		mode = ASSIGN_ONLY;
	else if (argc == 2 && strcmp(argv[1], "--mode=fused") == 0)
		mode = FUSED;
	else if (argc != 1 && (argc != 2 || strcmp(argv[1], "--mode=separate") != 0)) {
		fprintf(stderr, "Uso: %s [--mode=assign-only|--mode=separate|--mode=fused]\n", argv[0]);
		return EXIT_FAILURE;
	}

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
		if (mode == FUSED) {
			#pragma omp parallel for schedule(static) reduction(+:flips, count[:k], sum[:DIM*k])
			for (int i = 0; i < n; i++) {
				const double *point = x + i*DIM;
				int group = nearest_center(point, mean, k, cluster[i]);
				if (cluster[i] != group) {
					flips++;
					cluster[i] = group;
				}
				// Mesmo pontos que mantem o grupo contribuem para a media.
				accumulate_point(point, group, count, sum);
			}
		} else {
			#pragma omp parallel for schedule(static) reduction(+:flips)
			for (int i = 0; i < n; i++) {
				int group = nearest_center(x + i*DIM, mean, k, cluster[i]);
				if (cluster[i] != group) {
					flips++;
					cluster[i] = group;
				}
			}
			if (mode == SEPARATE) {
				#pragma omp parallel for schedule(static) reduction(+:count[:k], sum[:DIM*k])
				for (int i = 0; i < n; i++)
					accumulate_point(x + i*DIM, cluster[i], count, sum);
			} else {
				for (i = 0; i < n; i++)
					accumulate_point(x + i*DIM, cluster[i], count, sum);
			}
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
