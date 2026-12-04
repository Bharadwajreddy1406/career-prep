---
tags:
  - java
  - java/oop
type: concept
---

  
# Method overloading vs method overriding


## Question

What is the difference between overloading and overriding in Java?


## Answer

**Overriding** occurs when a subclass provides its own implementation for a method already defined in its superclass. **Overloading** happens when multiple methods in the same class share the same name but have different parameter lists.

## Usage Code Example

```java

class Parent {

    void display() {

        System.out.println("Parent display");

    }

}

  

class Child extends Parent {

    @Override

    void display() {

        System.out.println("Child display");

    }

    // Overloading: same method name, different parameters

    void display(String msg) {

        System.out.println("Child display with message: " + msg);

    }

    public static void main(String[] args) {

        Child c = new Child();

        c.display();            // Overridden method from Parent

        c.display("Hello");     // Overloaded method in Child

    }

}

```

  
## Example Input/Output

- **Input:** Running the `main` method in the `Child` class.

- **Output:**

  ```

  Child display

  Child display with message: Hello

  ```