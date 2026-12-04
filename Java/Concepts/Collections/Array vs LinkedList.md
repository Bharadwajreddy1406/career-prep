---
tags:
  - java
  - java/collections
type: concept
---

# Array vs LinkedList

**Question:**  
Explain the difference between an array and a linked list in Java.

**Answer:**  
Arrays are static data structures with a fixed size, where elements are accessed using an index. Linked lists are dynamic data structures made up of nodes, each containing data and a reference to the next node, which allows efficient insertions and deletions.

**Usage Code Example:**
```java
import java.util.Arrays;
import java.util.LinkedList;

public class ArrayVsLinkedList {
    public static void main(String[] args) {
        // Array example
        int[] array = {1, 2, 3, 4, 5};

        // LinkedList example
        LinkedList<Integer> list = new LinkedList<>();
        for (int num : array) {
            list.add(num);
        }
        
        System.out.println("Array: " + Arrays.toString(array));
        System.out.println("LinkedList: " + list);
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output:**
    
    ```
    Array: [1, 2, 3, 4, 5]
    LinkedList: [1, 2, 3, 4, 5]
    ```