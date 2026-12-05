# Repository Guidelines

## Project Structure

- `mpp_ref/` contains the sequential C implementation, the original problem statement, and the Python 2 input generator. Use this implementation as the baseline for correctness and timing.
- `openmp/` contains the parallel implementation and its Makefile. OpenMP currently distributes point assignment across threads. Accumulation and centroid updates run sequentially.
- `docs/` contains the algorithm walkthrough, annotated reference code, project progress, and prompts. The walkthrough includes a small input with expected centroids.

## Build and Run

Use GCC with OpenMP support and Make. Run these commands from the repository root with an input file of your choice.

```sh
make -C mpp_ref
make -C openmp
./mpp_ref/kmeans < input.txt
OMP_NUM_THREADS=4 ./openmp/kmeans < input.txt
```

Both programs read the cluster count, point count, initial centroids, and 3D points from standard input. Use `make -C openmp clean` before rebuilding with `make -C openmp DEBUG=-DDEBUG` to print each point's assigned cluster. The reference build accepts the same `DEBUG` flag.

## Coding Style

Follow the surrounding C code and use tabs for indentation. Makefile recipes also require tabs. Keep OpenMP loop temporaries scoped to their iterations and document changes to shared data or synchronization. Keep generated binaries, object files, and local benchmark inputs out of commits.

## Testing

Validation is manual. Run both versions on the same input and compare centroids and, with `DEBUG`, cluster assignments. Exclude the timing line from comparisons. Run the OpenMP build with 1, 2, and 4 threads, including a case with an equidistant point to check tie handling. When reporting performance, record input size, thread counts, and repeated timings.

## Commits and Pull Requests

Follow the history's short prefixes, such as `feat:`, `chore:`, and `docs:`, with a concise summary. In pull requests, describe the affected algorithm stage, list the commands used to verify it, and report any output or timing changes. Link a related issue when one exists.
