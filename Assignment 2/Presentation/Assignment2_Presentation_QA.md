# Assignment 2 – Presentation Q&A
**COMP-SCI 5592: Design and Analysis of Algorithms**  
**Presenters:** Tina Nguyen and Haoran

Practice questions with short, easy-to-speak answers. These are possible questions, not confirmed questions from the professor.

## Part 1 – Tina: Graph Labeling

### Basic understanding

**Q1. What is vertex k-labeling?**  
We assign positive integer labels to vertices so every edge has a unique weight. We want to minimize the largest label, k.

**Q2. How do you calculate an edge weight?**  
Add the labels of the two connected vertices.

**Q3. Can two vertices have the same label?**  
Yes, as long as all edge weights remain different.

**Q4. What is a generalized Petersen graph?**  
It has an outer cycle, inner connections, and spokes connecting the outer and inner vertices.

**Q5. How many vertices and edges does GP(n, p) have?**  
It has 2n vertices and 3n edges, with degree 3 at every vertex.

**Q6. What does p represent?**  
The connection step between inner vertices.

### Data structures and algorithms

**Q7. Why use an adjacency list instead of an adjacency matrix?** ⭐  
The graph is sparse, so an adjacency list saves memory and makes it easy to access neighbors.

**Q8. What is the space complexity of an adjacency list?**  
O(V + E), which becomes O(n) for generalized Petersen graphs.

**Q9. Why use two algorithms?** ⭐  
Backtracking finds optimal solutions, while greedy solves larger graphs faster.

**Q10. What is backtracking?**  
It tries possible labels and goes back to try another choice when a conflict occurs.

**Q11. What is the difference between brute force and backtracking?**  
Brute force checks every combination. Backtracking rejects invalid choices early.

**Q12. What is pruning?**  
Stopping a search branch when we know it cannot produce a valid solution.

**Q13. What is the greedy algorithm?**  
It assigns the smallest available label that satisfies the constraints at each step.

**Q14. Does greedy guarantee an optimal solution?** ⭐  
No. The best local choice does not always lead to the best overall solution.

**Q15. Why label the outer cycle first?**  
It establishes outer edge weights early and reduced the search effort in our tested instances.

**Q16. What is a two-hop conflict table?**  
It identifies vertices sharing a common neighbor. They cannot have the same label because that would create duplicate edge weights.

**Q17. How do you check whether an edge weight has been used?**  
We maintain a collection of used weights and check newly created weights before accepting a label.

### Mathematical questions

**Q18. What is edge irregularity strength?**  
The smallest possible k that allows every edge to have a unique weight.

**Q19. What is the theoretical lower bound?** ⭐

- General graph: `es(G) >= max(ceil((|E| + 1)/2), Delta(G))`
- Generalized Petersen graph: `es(GP(n,p)) >= ceil((3n + 1)/2)`

**Q20. Why is there a plus one in the formula?**  
The smallest edge weight is 2. Therefore, |E| distinct weights require a maximum weight of at least |E| + 1.

**Q21. Why divide by two?**  
The maximum possible edge weight is k + k = 2k.

**Q22. How do you prove GP(12, 5) is optimal?** ⭐  
It has 36 edges. The lower bound is ceil(37/2) = 19. Our valid solution also uses k = 19, so it is optimal.

**Q23. Why can't GP(12, 5) use k = 18?**  
Weights would range from 2 to 36, giving only 35 possible distinct weights for 36 edges.

**Q24. What does zero waste mean in your presentation?**  
The actual edge weights are consecutive without gaps or duplicates. For GP(12, 5), they range from 2 to 37.

**Q25. Does the lower bound always equal the optimal solution?** ⭐  
No. GP(3, 1) has a lower bound of 5, but the optimal value is 6.

**Q26. Did you prove every generalized Petersen graph reaches the lower bound?**  
No. We proved optimality for the tested instances, not every possible graph.

**Q27. Why include maximum degree in the lower-bound formula?**  
Edges sharing a vertex must have distinct weights, so its neighbors need distinct labels.

### Time and space complexity

**Q28. What is the time complexity of brute force?**  
O(|E| * k^(2n)). There are k^(2n) label combinations, and checking each can require examining all edges.

**Q29. What is the time complexity of backtracking?**  
Its worst-case time is exponential. Pruning improves practical performance but does not eliminate the exponential worst case.

**Q30. Why is greedy O(n²)?** ⭐  
There are 2n vertices and O(n) candidate labels to test per vertex, with constant degree and efficient conflict checks.

**Q31. Why is greedy space complexity O(n)?**  
The graph, labels, local conflicts, and used edge weights grow linearly for these bounded-degree graphs.

**Q32. Which algorithm is better for large graphs?**  
Greedy is more scalable, but it does not guarantee optimality.

**Q33. Does pruning change the worst-case complexity of backtracking?**  
No. It improves practical performance, but the worst case remains exponential.

**Q34. What is the difference between O(n), O(n log n), and O(n²)?**  
O(n) grows linearly, O(n log n) grows faster than linear, and O(n²) grows quadratically.

### Experimental results

**Q35. What is the largest graph you tested?**  
GP(1000, 51), with 2,000 vertices and 3,000 edges.

**Q36. How long did greedy take for the largest graph?**  
About 0.12 seconds, using about 3 MB of measured peak heap memory.

**Q37. Why didn't you run backtracking on the largest graph?**  
Its exponential worst-case complexity makes it impractical for very large graphs.

**Q38. What is the difference between a valid and an optimal solution?** ⭐  
A valid solution satisfies all constraints. An optimal solution also uses the smallest possible k.

**Q39. Why test ship wheel and crab graphs?**  
To check whether the approach works on other graph structures.

**Q40. What are your optimal results?**

| Graph | Optimal k |
|---|---:|
| GP(5, 2) | 8 |
| GP(12, 5) | 19 |
| GP(16, 5) | 25 |
| SW(8, 2) | 17 |
| Crab(4, 2) | 7 |
| Crab(8, 2) | 13 |

**Q41. What is the main limitation of your method?**  
Backtracking becomes expensive for large graphs, while greedy does not guarantee minimum k.

**Q42. How would you improve the algorithm?**  
Improve vertex ordering and pruning, explore better heuristics, and test larger graphs.

## Part 2 – Haoran: NLP

Tina should also review these questions because she presents the final summary.

| Possible question | Short answer |
|---|---|
| What is NLP? | Natural Language Processing allows computers to process and analyze human language. |
| Why use Shakespeare's text? | It is a large literary dataset with complex vocabulary and older English expressions. |
| What is KMP? | An efficient string-matching algorithm that avoids unnecessary repeated comparisons. |
| What is KMP's time complexity? | O(n + m) per search. |
| What is LPS? | Longest Proper Prefix that is also a Suffix. |
| What is tokenization? | Breaking text into words or tokens. |
| Why preserve internal apostrophes? | To handle older English expressions and contractions. |
| What is a hash collision? | Different keys map to the same starting table position. |
| How do you handle collisions? | Linear probing. |
| What is load factor? | Distinct stored keys divided by table capacity. |
| Why use a two-thirds threshold? | To reduce collisions and maintain efficient performance. |
| What are stopwords? | Common words removed during preprocessing. |
| What is Bag-of-Words? | Counting word frequencies without considering word order. |
| What is lemmatization? | Converting words to their base forms. |
| What is POS tagging? | Identifying grammatical categories such as nouns and verbs. |
| What is WordNet? | A lexical database used to validate words and base forms. |
| Which pipeline had better targeted accuracy? | Custom: 95%, versus NLTK: 87.5%. |
| Which pipeline was faster at full scale? | NLTK: 44.629 seconds, versus Custom: 46.587 seconds. |
| What was lemma agreement? | 99.46%. |
| Does 99.46% agreement mean 99.46% accuracy? | No. Agreement measures matching outputs, not correctness. |
| What was the main limitation? | One corpus and 40 targeted accuracy cases. |

## Part 3 – General questions for both presenters

**Q1. What was your main objective?**  
Design, implement, and compare algorithms based on correctness, efficiency, and scalability.

**Q2. What is the relationship between the two problems?**  
Both apply algorithm design, data structures, complexity, and performance analysis to different computational tasks.

**Q3. What was your individual contribution, Tina?**  
I worked on Problem 1: graph labeling, adjacency lists, backtracking, greedy algorithms, mathematical verification, and performance analysis.

**Q4. What was Haoran's contribution?**  
He worked on Problem 2: NLP pipelines, KMP, tokenization, hash tables, lemmatization, and experimental evaluation.

**Q5. What was the biggest challenge?**  
For graph labeling, reducing the search space while maintaining unique edge weights and finding optimal solutions.

**Q6. Why is time complexity important?**  
It explains how computational work grows as the input becomes larger.

**Q7. Why is space complexity important?**  
It explains how memory requirements grow with input size.

**Q8. Is a faster algorithm always better?**  
No. We also need to consider correctness, optimality, accuracy, and memory usage.

**Q9. What did you learn?**  
Choosing suitable algorithms and data structures improves performance. We also learned to balance optimality, accuracy, and efficiency.

**Q10. What would you do with more time?**  
Test more graph structures and datasets, improve the algorithms, and conduct more experiments.

## Part 4 – Calculation practice

Try answering before opening each answer.

**Q1. How many vertices does GP(20, 3) have?**

<details>
<summary>Show answer</summary>

40 vertices, because |V| = 2n.

</details>

**Q2. How many edges does GP(20, 3) have?**

<details>
<summary>Show answer</summary>

60 edges, because |E| = 3n.

</details>

**Q3. What is the lower bound for GP(20, 3)?**

<details>
<summary>Show answer</summary>

ceil((60 + 1)/2) = 31.

</details>

**Q4. What is the maximum edge weight when k = 15?**

<details>
<summary>Show answer</summary>

30, because 2k = 30.

</details>

**Q5. How many distinct weights are possible when k = 15?**

<details>
<summary>Show answer</summary>

29, from 2 through 30.

</details>

**Q6. A graph has 100 edges and maximum degree 3. What is its lower bound?**

<details>
<summary>Show answer</summary>

ceil((100 + 1)/2) = 51.

</details>

**Q7. If the lower bound is 19 and greedy returns 27, is 27 optimal?**

<details>
<summary>Show answer</summary>

Not necessarily. For GP(12, 5), it is not optimal because backtracking finds 19.

</details>

**Q8. If the input doubles, how does O(n²) work change?**

<details>
<summary>Show answer</summary>

Approximately four times as much work, assuming quadratic growth.

</details>

**Q9. If the input doubles, how does O(n) work change?**

<details>
<summary>Show answer</summary>

Approximately twice as much work.

</details>

**Q10. If the lower bound is 25 and a valid solution uses k = 25, what does that prove?**

<details>
<summary>Show answer</summary>

The solution is optimal.

</details>

## Tina’s 10 most important things to memorize

| Keyword | Remember this |
|---|---|
| Vertex labeling | Unique edge weights |
| Adjacency list | Saves memory for sparse graphs |
| Backtracking | Optimal solution through complete search |
| Pruning | Reject invalid choices early |
| Greedy | Fast, but not always optimal |
| Lower bound | ceil((3n + 1)/2) for GP graphs |
| Optimality proof | Valid solution equals lower bound |
| Greedy complexity | O(n²) time, O(n) space |
| GP(12, 5) | Optimal k = 19 |
| Largest graph | 2,000 vertices in 0.12 seconds |

**Important:** Do not claim that greedy always finds an optimal solution, pruning makes backtracking polynomial, or tested results prove optimality for every generalized Petersen graph.
