---
tags:
  - java
  - java/core
  - oca
type: concept
---

# What is the static keyword for?

**Question:**  
What is the purpose of the static keyword in Java?

**Answer:**  
The static keyword in Java is used to create members that belong to the class itself rather than to individual objects. It can be used with:
- **Static variables:** Shared by all objects of the class (class-level variables).
- **Static methods:** Can be called without creating an instance of the class.
- **Static blocks:** Executed when the class is first loaded, useful for initialization tasks.
- **Static nested classes:** Inner classes that do not depend on an instance of the outer class.

**Usage Code Example:**
```java
public class StaticDemo {
    // Static variable: shared among all instances
    static int count = 0;
    
    // Static block: executed when the class is loaded
    static {
        System.out.println("Static block executed: initializing static resources");
    }
    
    // Instance variable: unique to each object
    int id;
    
    // Constructor increments the static count
    public StaticDemo() {
        count++;
        id = count;
    }
    
    // Static method: can be called without an instance
    public static void displayCount() {
        System.out.println("Total objects created: " + count);
    }
    
    // Static nested class: does not require an instance of StaticDemo
    static class Nested {
        void greet() {
            System.out.println("Hello from static nested class!");
        }
    }
    
    public static void main(String[] args) {
        // Create instances of StaticDemo
        StaticDemo obj1 = new StaticDemo();
        StaticDemo obj2 = new StaticDemo();
        
        // Call static method
        displayCount();
        
        // Use static nested class
        StaticDemo.Nested nestedObj = new StaticDemo.Nested();
        nestedObj.greet();
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output:**
    
    ```
    Static block executed: initializing static resources
    Total objects created: 2
    Hello from static nested class!
    ```