CFLAGS += -O3 $(DEBUG)
OPENMP_FLAGS = -fopenmp

.PHONY: all clean

all: kmeans

kmeans: kmeans.o
	$(CC) $(LDFLAGS) $(OPENMP_FLAGS) $^ $(LDLIBS) -o $@

kmeans.o: kmeans.c
	$(CC) $(CPPFLAGS) $(CFLAGS) $(OPENMP_FLAGS) -c $< -o $@

clean:
	$(RM) kmeans kmeans.o
