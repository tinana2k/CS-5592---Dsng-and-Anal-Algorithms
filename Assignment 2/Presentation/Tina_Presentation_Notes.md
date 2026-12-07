# Assignment 2 – Tina Nguyen's Presentation Notes

**Course:** COMP-SCI 5592 – Design and Analysis of Algorithms  
**Presenters:** Tina Nguyen and Haoran  
**Tina's slides:** 1–8 and 21–23  
**Suggested time:** Up to 13 minutes for Tina, within the 30-minute group presentation including Q&A.

## Part 1 – Opening and Graph Labeling

### Slide 1 – Introduction

Good afternoon, everyone.

My name is Tina Nguyen, and this is my teammate, Haoran. Today, we are going to present our Assignment 2 for Design and Analysis of Algorithms.

Our project focuses on two different problems. The first problem is vertex labeling in graphs, and the second problem is comparing two Natural Language Processing pipelines.

Although these problems are different, both focus on algorithm design, efficiency, and performance.

I will present the first problem, and then Haoran will explain the second problem. Finally, I will summarize our main results.

### Slide 2 – Agenda and Work Distribution

Before we start, I would like to briefly explain how we divided our work.

For my part, I worked on generalized Petersen graphs, graph data structures, backtracking, and greedy algorithms. I also tested different graph sizes and analyzed their performance.

For Haoran's part, he worked on text preprocessing using the Shakespeare dataset. He compared the built-in NLTK pipeline with our custom NLP pipeline.

We evaluated both problems based on correctness, execution time, memory usage, and scalability.

### Slide 3 – Graph Labeling Theory

First, let's talk about the basic idea of graph labeling.

We assign a positive integer to each vertex. The weight of an edge is calculated by adding the labels of its two connected vertices.

For example, if one vertex has label 2 and another has label 3, the edge weight is 5.

The main requirement is that every edge must have a different weight.

Our goal is to find the smallest possible value of k while satisfying this requirement.

The formula on this slide gives us a theoretical lower bound. If our algorithm finds a valid solution equal to this lower bound, we can prove that the solution is optimal.

### Slide 4 – Generalized Petersen Graphs

For Problem 1, we mainly worked with generalized Petersen graphs.

As you can see in the picture, the graph has three main parts: the outer cycle, the inner star, and the spokes connecting them.

A generalized Petersen graph has 2n vertices and 3n edges. Each vertex has exactly three neighbors.

For the data structure, I selected an adjacency list instead of an adjacency matrix because the graph is sparse, and an adjacency list requires less memory.

The main challenge is assigning vertex labels without creating duplicate edge weights.

To solve this problem, I implemented two different algorithms.

### Slide 5 – Brute Force vs. Greedy

The first approach is exact backtracking.

A simple brute-force method would try every possible combination of labels. However, the number of combinations becomes extremely large as the graph grows.

To improve this, I used backtracking with pruning. Whenever a label creates a conflict, the algorithm rejects that choice and tries another one.

I also used sequential traversal, meaning that I label the outer cycle first and then move to the inner vertices.

The second approach is the greedy algorithm. It assigns the smallest available label that does not create a conflict.

The main difference is that backtracking can find an optimal solution, while greedy focuses on speed and scalability.

The greedy algorithm has a time complexity of O of n squared and a space complexity of O of n.

### Slide 6 – Exact Solution: GP(12, 5)

Here is one of our main examples, GP(12, 5).

This graph has 24 vertices and 36 edges.

Using the lower-bound formula, we calculate that the minimum possible value of k is at least 19.

Our backtracking algorithm successfully finds a solution with k equal to 19 in about 0.002 seconds.

As you can see in the graph, all 36 edge weights are different, ranging from 2 to 37.

Since our result matches the theoretical lower bound, we can confirm that 19 is the optimal solution.

This is an important result because we are not only finding a valid solution but also proving its optimality.

### Slide 7 – Benchmark Results

This slide shows the performance of both algorithms using different graph sizes.

For smaller graphs, backtracking successfully finds optimal solutions. However, its execution time increases as the graph becomes larger.

One exception to reaching the theoretical lower bound is GP(3, 1), where the optimal value is 6 instead of 5.

The greedy algorithm is much more scalable.

For our largest tested graph, which contains 2,000 vertices and 3,000 edges, the greedy algorithm only takes about 0.12 seconds and uses about 3 megabytes of peak memory.

The chart on the left shows execution time, while the chart on the right shows memory usage.

Overall, backtracking is better when we need an optimal solution, while greedy is more practical for large graphs.

### Slide 8 – Ship Wheel and Crab Graphs

To see whether our algorithm works on other graph structures, I also tested ship wheel and crab graphs.

The ship wheel graph has a center vertex, a surrounding cycle, and additional vertices connected to the cycle.

For the ship wheel example, the theoretical lower bound is 17, and our algorithm also finds 17.

For the two crab graphs, we successfully find optimal values of 7 and 13.

These results show that our approach is not limited to generalized Petersen graphs. It can also work with other graph structures.

That concludes the first part of our project.

Now, I would like to pass the presentation to Haoran, who will explain our second problem about Natural Language Processing.

---

*Haoran presents slides 9–20. Tina resumes at slide 21.*

## Part 2 – Summary and Wrap-Up

### Slide 21 – Summary of Methods and Time Complexity

Thank you, Haoran.

This slide summarizes the main algorithms and their computational complexity from both parts of our project.

For Problem 1, backtracking helps us find optimal graph-labeling solutions, but its worst-case execution time is exponential.

The greedy algorithm is more scalable, with a time complexity of O of n squared and a space complexity of O of n.

For Problem 2, we used KMP, a linear scanner, a custom hash table, and a rule-based lemmatizer.

Both NLP pipelines showed approximately linear growth in execution time and memory usage.

The main lesson from both problems is that choosing the right algorithm and data structure can significantly improve computational efficiency.

### Slide 22 – Conclusions and Key Achievements

To conclude our project, we achieved several important results.

For graph labeling, we successfully found optimal solutions for several generalized Petersen graphs, ship wheel graphs, and crab graphs.

Our greedy algorithm also successfully processed a graph with 2,000 vertices in approximately 0.12 seconds.

For NLP, our custom pipeline achieved 95 percent accuracy on the targeted examples, compared to 87.5 percent for the built-in method.

Both NLP pipelines also showed high output agreement and similar computational performance.

Through this assignment, we gained a better understanding of algorithm design, data structures, time complexity, memory usage, and the importance of balancing correctness with efficiency.

Overall, we successfully applied the concepts we learned in class to two different computational problems.

### Slide 23 – Thank You and Q&A

That brings us to the end of our presentation.

We hope our presentation has provided a clear understanding of our algorithms, implementations, and experimental results.

On behalf of both Haoran and myself, thank you, Professor and everyone, for your time and attention.

We are happy to answer any questions.
