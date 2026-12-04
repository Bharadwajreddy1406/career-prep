---
tags:
  - java
  - dsa
  - dsa/graphs
type: concept
---

# BFS vs DFS

**Question:**  
Explain the difference between Breadth First Search (BFS) and Depth First Search (DFS) when traversing graphs.

**Answer:**  
BFS and DFS are both graph traversal algorithms. **BFS** explores all the neighbors of a node before moving to the next level (level-by-level traversal), while **DFS** dives deep into one branch before backtracking. The choice between BFS and DFS depends on the specific problem and the structure of the graph.

**Usage Code Example:**
```java
import java.util.*;

public class GraphTraversal {
    private Map<Integer, List<Integer>> graph = new HashMap<>();

    public GraphTraversal() {
        // Constructing a sample graph
        graph.put(0, Arrays.asList(1, 2));
        graph.put(1, Arrays.asList(0, 3, 4));
        graph.put(2, Arrays.asList(0));
        graph.put(3, Arrays.asList(1));
        graph.put(4, Arrays.asList(1));
    }
    
    // BFS implementation
    public void bfs(int start) {
        Set<Integer> visited = new HashSet<>();
        Queue<Integer> queue = new LinkedList<>();
        queue.add(start);
        visited.add(start);
        System.out.print("BFS: ");
        while (!queue.isEmpty()) {
            int node = queue.poll();
            System.out.print(node + " ");
            for (int neighbor : graph.getOrDefault(node, new ArrayList<>())) {
                if (!visited.contains(neighbor)) {
                    visited.add(neighbor);
                    queue.add(neighbor);
                }
            }
        }
        System.out.println();
    }
    
    // DFS implementation
    public void dfs(int start) {
        Set<Integer> visited = new HashSet<>();
        System.out.print("DFS: ");
        dfsHelper(start, visited);
        System.out.println();
    }
    
    private void dfsHelper(int node, Set<Integer> visited) {
        visited.add(node);
        System.out.print(node + " ");
        for (int neighbor : graph.getOrDefault(node, new ArrayList<>())) {
            if (!visited.contains(neighbor)) {
                dfsHelper(neighbor, visited);
            }
        }
    }
    
    public static void main(String[] args) {
        GraphTraversal traversal = new GraphTraversal();
        traversal.bfs(0);
        traversal.dfs(0);
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output (order may vary):**
    
    ```
    BFS: 0 1 2 3 4 
    DFS: 0 1 3 4 2 
    ```