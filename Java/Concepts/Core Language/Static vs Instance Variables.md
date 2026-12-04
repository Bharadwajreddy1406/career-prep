---
tags:
  - java
  - java/core
type: concept
---

# Static variables vs instance variables

## Question
What is the difference between a static and instance variable?

## Answer
A **static variable** is a member variable shared by all instances of a class. It is declared using the `static` keyword. An **instance variable** is unique to each object of a class and is created when the object is instantiated.

## Usage Code Example
```java
public class VariableExample {
    static int staticCounter = 0; // Shared across all instances
    int instanceCounter = 0;      // Unique to each instance
    
    public void increment() {
        staticCounter++;
        instanceCounter++;
    }
    
    public static void main(String[] args) {
        VariableExample obj1 = new VariableExample();
        VariableExample obj2 = new VariableExample();
        
        obj1.increment();
        obj2.increment();
        
        System.out.println("Static Counter: " + VariableExample.staticCounter);
        System.out.println("Obj1 Instance Counter: " + obj1.instanceCounter);
        System.out.println("Obj2 Instance Counter: " + obj2.instanceCounter);
    }
}
```

## Example Input/Output
- **Input:** Running the `main` method.
- **Output:**
  ```
  Static Counter: 2
  Obj1 Instance Counter: 1
  Obj2 Instance Counter: 1
  ```

