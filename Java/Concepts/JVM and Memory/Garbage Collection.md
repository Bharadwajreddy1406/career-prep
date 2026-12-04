---
tags:
  - java
  - java/jvm
type: concept
---

# Garbage collection

**Question:**  
Explain the concept of garbage collection in Java.

**Answer:**  
Garbage collection in Java is the process of automatically managing memory by identifying and reclaiming memory used by objects that are no longer in use. This helps prevent memory leaks and optimizes resource usage.

**Usage Code Example:**
```java
public class GarbageCollectionDemo {
    public static void main(String[] args) {
        GarbageCollectionDemo obj = new GarbageCollectionDemo();
        // Make the object eligible for garbage collection
        obj = null;
        // Request garbage collection (note: not guaranteed to run immediately)
        System.gc();
        System.out.println("Requested garbage collection");
    }
    
    @Override
    protected void finalize() throws Throwable {
        System.out.println("Garbage collector invoked finalize()");
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output (may vary):**
    
    ```
    Requested garbage collection
    Garbage collector invoked finalize()
    ```