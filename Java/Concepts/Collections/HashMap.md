---
tags:
  - java
  - java/collections
type: concept
---

# HashMap

**Question:**  
Explain the concept of a HashMap in Java.

**Answer:**  
A HashMap in Java is a data structure that stores key-value pairs. It uses a hash function to map keys to their corresponding values, enabling fast lookups if you know the key. It's similar to a dictionary where you can quickly find a value based on a given key.

**Usage Code Example:**
```java
import java.util.HashMap;

public class HashMapDemo {
    public static void main(String[] args) {
        HashMap<String, Integer> ages = new HashMap<>();
        ages.put("Alice", 30);
        ages.put("Bob", 25);
        ages.put("Charlie", 35);
        
        System.out.println("Alice's age: " + ages.get("Alice"));
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output:**
    
    ```
    Alice's age: 30
    ```