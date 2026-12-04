---
tags:
  - java
  - java/oop
type: concept
---

  
# Interface vs abstract class

## Question

Can you explain the difference between an interface and an abstract class in Java?

## Answer

An **interface** is a blueprint for a class that defines methods without implementation (except default methods in newer Java versions). An **abstract class** can include both abstract methods (without implementation) and concrete methods (with implementation), providing more flexibility for sharing code among related classes.

## Usage Code Example

```java

interface Animal {

    void makeSound();

}

abstract class Dog implements Animal {

    // Abstract method specific to Dog

    abstract void fetch();

  

    // Concrete method available to all subclasses

    public void bark() {

        System.out.println("Woof!");

    }

}


class Bulldog extends Dog {

    @Override

    public void makeSound() {

        System.out.println("Growl");

    }

    @Override

    void fetch() {

        System.out.println("Fetching...");

    }

    public static void main(String[] args) {

        Bulldog dog = new Bulldog();

        dog.makeSound();
        dog.bark();

        dog.fetch();

    }

}

```
## Example Input/Output
- **Input:** Running the `main` method in the `Bulldog` class.
- **Output:**

  ```
  Growl
  Woof!
  Fetching...

  ```
