#set page(width: 25.4cm, height: 14.29cm, margin: (x: 1.6cm, top: 1.4cm, bottom: 1.8cm), footer: context {
  set text(size: 11pt, fill: gray)
  align(left)[Algorithms and Data Structures -- Bocconi University]
})
#set text(font: "Libertinus Serif", size: 20pt)
#set par(leading: 0.7em)
#show heading.where(level: 1): set text(size: 30pt, fill: rgb("#0b3d91"))
#show heading.where(level: 1): set block(below: 0.9em)
#set list(spacing: 0.9em)
#v(3cm)
= Algorithms and Data Structures
#text(size: 24pt)[Lecture 5: Sorting, graphs and dynamic programming]
#v(1fr)
Prof. L. Conti

#pagebreak()
= Outline
+ Sorting
+ Graphs
+ Dynamic programming
+ Wrap up

#pagebreak()
#align(center + horizon)[
  #text(size: 22pt, fill: gray)[Part 1]
  #v(0.3em)
  #text(size: 44pt, weight: "bold", fill: rgb("#7a1f1f"))[Sorting]
]

#pagebreak()
= Why sorting matters
- Searching a sorted array takes $O(log n)$ instead of $O(n)$.
- Many algorithms assume sorted input.
- A good first example of algorithm analysis.

#pagebreak()
= Insertion sort: one pass
- Keep a sorted prefix of the array.

#pagebreak()
= Insertion sort: one pass
- Keep a sorted prefix of the array.
- Take the next element.

#pagebreak()
= Insertion sort: one pass
- Keep a sorted prefix of the array.
- Take the next element.
- Shift larger elements one place right.

#pagebreak()
= Insertion sort: one pass
- Keep a sorted prefix of the array.
- Take the next element.
- Shift larger elements one place right.
- Drop the element into the gap.

#pagebreak()
= Insertion sort: cost
- Worst case: reversed input, every element shifts all the way.
- $T(n) = 1 + 2 + dots + (n - 1) = n(n - 1) / 2 = O(n^2)$.
- Best case: already sorted, $O(n)$.

#pagebreak()
= Merge sort: the idea
- Split the array in two halves.
- Sort each half recursively.
- Merge the two sorted halves in linear time.

#pagebreak()
= Merge sort: recurrence
$ T(n) = 2 T(n / 2) + c n $
- Unrolling gives $log_2 n$ levels of work $c n$ each.
- Hence $T(n) = O(n log n)$.

#pagebreak()
= Quicksort
- Pick a pivot, partition into smaller and larger elements.
- Recurse on both sides.
- Expected $O(n log n)$, worst case $O(n^2)$ for bad pivots.

#pagebreak()
#align(center + horizon)[
  #text(size: 22pt, fill: gray)[Part 2]
  #v(0.3em)
  #text(size: 44pt, weight: "bold", fill: rgb("#7a1f1f"))[Graphs]
]

#pagebreak()
= Graph representations
- Adjacency matrix: $O(V^2)$ space, edge test in $O(1)$.
- Adjacency list: $O(V + E)$ space, good for sparse graphs.
- Most real graphs are sparse.

#pagebreak()
= Breadth-first search
- Put the start vertex in a queue and mark it.

#pagebreak()
= Breadth-first search
- Put the start vertex in a queue and mark it.
- Pop the front vertex $u$.

#pagebreak()
= Breadth-first search
- Put the start vertex in a queue and mark it.
- Pop the front vertex $u$.
- Look at every neighbour of $u$.

#pagebreak()
= Breadth-first search
- Put the start vertex in a queue and mark it.
- Pop the front vertex $u$.
- Look at every neighbour of $u$.
- Mark and enqueue each unseen neighbour.

#pagebreak()
= Breadth-first search
- Put the start vertex in a queue and mark it.
- Pop the front vertex $u$.
- Look at every neighbour of $u$.
- Mark and enqueue each unseen neighbour.
- Repeat until the queue is empty.

#pagebreak()
= BFS: complexity
- Every vertex is enqueued once, every edge examined twice.
- Total time $O(V + E)$.
- BFS finds shortest paths in unweighted graphs.

#pagebreak()
= Depth-first search
- Go as deep as possible, then backtrack.
- Implemented with recursion or an explicit stack.
- Used for cycle detection and topological sort.

#pagebreak()
= Shortest paths: Dijkstra
- Maintain a priority queue of tentative distances.
- Repeatedly settle the closest unsettled vertex.
- Needs non-negative edge weights; runs in $O((V + E) log V)$.

#pagebreak()
#align(center + horizon)[
  #text(size: 22pt, fill: gray)[Part 3]
  #v(0.3em)
  #text(size: 44pt, weight: "bold", fill: rgb("#7a1f1f"))[Dynamic programming]
]

#pagebreak()
= Dynamic programming: the idea
- Break the problem into overlapping subproblems.
- Store the result of each subproblem in a table.
- Combine stored results instead of recomputing them.

#pagebreak()
= Example: Fibonacci with memoisation
$ F(n) = F(n - 1) + F(n - 2), quad F(0) = 0, F(1) = 1 $
- Naive recursion takes exponential time.
- With a table: $O(n)$ time and $O(n)$ space.

#pagebreak()
= Example: knapsack
- Items with weight $w_i$ and value $v_i$, capacity $W$.
- $K(i, c) = max(K(i - 1, c), v_i + K(i - 1, c - w_i))$.
- Table of size $n times W$, so $O(n W)$ time.

#pagebreak()
#align(center + horizon)[
  #text(size: 22pt, fill: gray)[Part 4]
  #v(0.3em)
  #text(size: 44pt, weight: "bold", fill: rgb("#7a1f1f"))[Wrap up]
]

#pagebreak()
= Summary
- Sorting: insertion sort $O(n^2)$, merge sort $O(n log n)$.
- Graphs: BFS and DFS in $O(V + E)$.
- Dynamic programming: store subproblem answers.

#pagebreak()
= Exam information
- Written exam, 90 minutes, no notes.
- Pseudocode questions and short proofs.
- Past papers are on the course page.

#pagebreak()
= Questions?
Office hours: Tuesday 14:00 to 16:00, room 3.E4.
