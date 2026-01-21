# Runtime & Space Complexity in Financial Signal Processing

This report compares multiple moving-average trading strategies using **theoretical Big-O analysis** and **empirical profiling** (runtime + memory) across input sizes.

## Benchmark Results (Runtime)

| Strategy | N ticks | Runtime (s) |
|---|---:|---:|
| NaiveMovingAverageStrategy | 1000 | 0.001656 |
| NaiveMovingAverageStrategy | 10000 | 0.054594 |
| NaiveMovingAverageStrategy | 100000 | 4.243812 |
| OptimizedCumulativeAverageStrategy | 1000 | 0.001469 |
| OptimizedCumulativeAverageStrategy | 10000 | 0.014640 |
| OptimizedCumulativeAverageStrategy | 100000 | 0.142505 |
| WindowedMovingAverageStrategy(k=10) | 1000 | 0.001542 |
| WindowedMovingAverageStrategy(k=10) | 10000 | 0.015163 |
| WindowedMovingAverageStrategy(k=10) | 100000 | 0.149781 |

## Benchmark Results (Memory)

| Strategy | N ticks | Peak Memory (MB) |
|---|---:|---:|
| NaiveMovingAverageStrategy | 1000 | 104.016 |
| NaiveMovingAverageStrategy | 10000 | 103.750 |
| NaiveMovingAverageStrategy | 100000 | 101.551 |
| OptimizedCumulativeAverageStrategy | 1000 | 103.504 |
| OptimizedCumulativeAverageStrategy | 10000 | 103.484 |
| OptimizedCumulativeAverageStrategy | 100000 | 101.883 |
| WindowedMovingAverageStrategy(k=10) | 1000 | 103.535 |
| WindowedMovingAverageStrategy(k=10) | 10000 | 103.512 |
| WindowedMovingAverageStrategy(k=10) | 100000 | 101.949 |

## Scaling Plots

- Runtime vs N: `artifacts/runtime_vs_n.png`
- Memory vs N: `artifacts/memory_vs_n.png`

![Runtime vs N](artifacts/runtime_vs_n.png)
![Memory vs N](artifacts/memory_vs_n.png)


## Theoretical Complexity (Big-O)

### Data ingestion + storage
- Parsing CSV into a list of `MarketDataPoint`:
  - Time: O(N)
  - Space: O(N) (stores all ticks in memory)

### NaiveMovingAverageStrategy
- Per tick (for a given symbol with m historical prices):
  - Time: O(m) due to `sum(prices)` over full history
  - Space: O(m) history storage
- Worst case over N ticks: Time O(N^2), Space O(N)

### WindowedMovingAverageStrategy (window size k)
- Per tick:
  - Time: O(1) (deque push/pop + sum update)
  - Space: O(k) per symbol (bounded buffer)
- Over N ticks: Time O(N), Space O(k * S)

### OptimizedCumulativeAverageStrategy
- Per tick:
  - Time: O(1) (update count + sum)
  - Space: O(1) per symbol
- Over N ticks: Time O(N), Space O(S)


## Narrative Summary

- The **naive** strategy scales poorly because it recomputes the moving average by summing the full history each tick, leading to quadratic behavior in the worst case.
- The **windowed** strategy bounds memory to the most recent window and maintains a running sum, giving linear time overall and stable memory.
- The **optimized cumulative** strategy removes full-history storage entirely (per-symbol running sum + count), making it both fast and memory-efficient, but it computes a cumulative average rather than a fixed-window average.

### cProfile Hotspots — NaiveMovingAverageStrategy @ N=1000

```text
6004 function calls in 0.003 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.003    0.003 profiler.py:23(_run_strategy)
     1000    0.001    0.000    0.002    0.000 strategies.py:31(generate_signals)
     1000    0.001    0.000    0.001    0.000 <string>:2(__init__)
     1000    0.000    0.000    0.000    0.000 {built-in method builtins.sum}
        1    0.000    0.000    0.000    0.000 strategies.py:28(reset)
     1000    0.000    0.000    0.000    0.000 {method 'append' of 'list' objects}
     2000    0.000    0.000    0.000    0.000 {built-in method builtins.len}
        1    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — NaiveMovingAverageStrategy @ N=10000

```text
60004 function calls in 0.063 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.004    0.004    0.063    0.063 profiler.py:23(_run_strategy)
    10000    0.009    0.000    0.059    0.000 strategies.py:31(generate_signals)
    10000    0.042    0.000    0.042    0.000 {built-in method builtins.sum}
    10000    0.007    0.000    0.007    0.000 <string>:2(__init__)
    20000    0.001    0.000    0.001    0.000 {built-in method builtins.len}
    10000    0.001    0.000    0.001    0.000 {method 'append' of 'list' objects}
        1    0.000    0.000    0.000    0.000 strategies.py:28(reset)
        1    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — NaiveMovingAverageStrategy @ N=100000

```text
600004 function calls in 4.330 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.039    0.039    4.330    4.330 profiler.py:23(_run_strategy)
   100000    0.100    0.000    4.287    0.000 strategies.py:31(generate_signals)
   100000    4.101    0.000    4.101    0.000 {built-in method builtins.sum}
   100000    0.077    0.000    0.077    0.000 <string>:2(__init__)
   200000    0.009    0.000    0.009    0.000 {built-in method builtins.len}
   100000    0.005    0.000    0.005    0.000 {method 'append' of 'list' objects}
        1    0.000    0.000    0.000    0.000 strategies.py:28(reset)
        1    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — OptimizedCumulativeAverageStrategy @ N=1000

```text
3005 function calls in 0.002 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.002    0.002 profiler.py:23(_run_strategy)
     1000    0.001    0.000    0.001    0.000 strategies.py:107(generate_signals)
     1000    0.001    0.000    0.001    0.000 <string>:2(__init__)
     1000    0.000    0.000    0.000    0.000 {built-in method builtins.len}
        1    0.000    0.000    0.000    0.000 strategies.py:103(reset)
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — OptimizedCumulativeAverageStrategy @ N=10000

```text
30005 function calls in 0.018 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.003    0.003    0.018    0.018 profiler.py:23(_run_strategy)
    10000    0.007    0.000    0.014    0.000 strategies.py:107(generate_signals)
    10000    0.007    0.000    0.007    0.000 <string>:2(__init__)
    10000    0.000    0.000    0.000    0.000 {built-in method builtins.len}
        1    0.000    0.000    0.000    0.000 strategies.py:103(reset)
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — OptimizedCumulativeAverageStrategy @ N=100000

```text
300005 function calls in 0.173 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.029    0.029    0.173    0.173 profiler.py:23(_run_strategy)
   100000    0.072    0.000    0.141    0.000 strategies.py:107(generate_signals)
   100000    0.069    0.000    0.069    0.000 <string>:2(__init__)
   100000    0.004    0.000    0.004    0.000 {built-in method builtins.len}
        1    0.000    0.000    0.000    0.000 strategies.py:103(reset)
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
```

### cProfile Hotspots — WindowedMovingAverageStrategy(k=10) @ N=1000

```text
6955 function calls in 0.002 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.002    0.002 profiler.py:23(_run_strategy)
     1000    0.001    0.000    0.002    0.000 strategies.py:69(generate_signals)
     1000    0.001    0.000    0.001    0.000 <string>:2(__init__)
     3000    0.000    0.000    0.000    0.000 {built-in method builtins.len}
     1000    0.000    0.000    0.000    0.000 {method 'append' of 'collections.deque' objects}
      950    0.000    0.000    0.000    0.000 {method 'popleft' of 'collections.deque' objects}
        1    0.000    0.000    0.000    0.000 strategies.py:65(reset)
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — WindowedMovingAverageStrategy(k=10) @ N=10000

```text
69955 function calls in 0.023 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.003    0.003    0.023    0.023 profiler.py:23(_run_strategy)
    10000    0.011    0.000    0.020    0.000 strategies.py:69(generate_signals)
    10000    0.007    0.000    0.007    0.000 <string>:2(__init__)
    30000    0.001    0.000    0.001    0.000 {built-in method builtins.len}
    10000    0.000    0.000    0.000    0.000 {method 'append' of 'collections.deque' objects}
     9950    0.000    0.000    0.000    0.000 {method 'popleft' of 'collections.deque' objects}
        1    0.000    0.000    0.000    0.000 strategies.py:65(reset)
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### cProfile Hotspots — WindowedMovingAverageStrategy(k=10) @ N=100000

```text
699955 function calls in 0.224 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.029    0.029    0.224    0.224 profiler.py:23(_run_strategy)
   100000    0.106    0.000    0.191    0.000 strategies.py:69(generate_signals)
   100000    0.068    0.000    0.068    0.000 <string>:2(__init__)
   300000    0.012    0.000    0.012    0.000 {built-in method builtins.len}
   100000    0.004    0.000    0.004    0.000 {method 'append' of 'collections.deque' objects}
    99950    0.004    0.000    0.004    0.000 {method 'popleft' of 'collections.deque' objects}
        1    0.000    0.000    0.000    0.000 strategies.py:65(reset)
        2    0.000    0.000    0.000    0.000 {method 'clear' of 'dict' objects}
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

