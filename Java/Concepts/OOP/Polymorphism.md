---
tags:
  - java
  - java/oop
type: concept
---

  
# Polymorphism


## Question

Explain the concept of polymorphism in Java and give an example.

  
## Answer

**Polymorphism** in Java means that an object can take on multiple forms. It allows you to use a common interface to interact with objects of different classes. This enables more flexible and maintainable code, as the same method call can behave differently depending on the object's actual class.


## Usage Code Example

```java

class Animal {

    void makeSound() {

        System.out.println("Some generic animal sound");

    }

}

  

class Cat extends Animal {

    @Override

    void makeSound() {

        System.out.println("Meow");

    }

}

  

class Dog extends Animal {

    @Override

    void makeSound() {

        System.out.println("Woof");

    }

}

  

public class TestPolymorphism {

    public static void main(String[] args) {

        Animal myCat = new Cat();

        Animal myDog = new Dog();

        myCat.makeSound(); // Calls Cat's version: Meow

        myDog.makeSound(); // Calls Dog's version: Woof

    }

}

```

  

## Example Input/Output

- **Input:** Running the `main` method in `TestPolymorphism`.

- **Output:**

  ```

  Meow

  Woof

  ```