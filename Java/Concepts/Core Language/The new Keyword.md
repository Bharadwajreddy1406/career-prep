---
tags:
  - java
  - java/core
  - oca
type: concept
---

# What keyword creates an instance of a class?

**Question:**  
What Keyword is used to create an instance of a class?

**Answer:**  
The **new** keyword is used to instantiate a class, creating an object in memory and returning a reference to it.

**Usage Code Example:**
```java
public class InstanceExample {
    public InstanceExample() {
        System.out.println("Instance created!");
    }
    
    public static void main(String[] args) {
        // Creating an instance using the new keyword
        InstanceExample obj = new InstanceExample();
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output:**
    
    ```
    Instance created!
    ```