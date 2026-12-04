---
tags:
  - java
  - dsa
type: concept
---

# Recursion

**Question:**  
Explain the concept of recursion in Java.

**Answer:**  
Recursion is a programming technique where a method calls itself to solve a problem by breaking it down into smaller subproblems. It is essential to define a base case to prevent infinite recursion.

**Usage Code Example:**
```java
public class RecursionDemo {
    public static int factorial(int n) {
        if (n == 0) { // Base case
            return 1;
        }
        return n * factorial(n - 1); // Recursive call
    }

    public static void main(String[] args) {
        int num = 5;
        System.out.println("Factorial of " + num + " is: " + factorial(num));
    }
}
````

**Example Input/Output:**

- **Input:** `factorial(5)`
- **Output:**
    
    ```
    Factorial of 5 is: 120
    ```