---
tags:
  - java
  - java/oop
type: concept
---

# Inheritance


## Question

Explain the concept of inheritance in Java.

## Answer

**Inheritance** is a mechanism that allows you to create new classes (subclasses) from existing classes (superclasses). The subclass inherits the properties and methods of the superclass, promoting code reusability and creating a hierarchical relationship between classes.

## Usage Code Example

```java

class Vehicle {

    void start() {

        System.out.println("Vehicle starting");

    }

}

  

class Car extends Vehicle {

    void drive() {

        System.out.println("Car driving");

    }

    public static void main(String[] args) {

        Car myCar = new Car();

        myCar.start();  // Inherited method from Vehicle

        myCar.drive();  // Method specific to Car

    }

}

```


## Example Input/Output

- **Input:** Running the `main` method in the `Car` class.

- **Output:**

  ```

  Vehicle starting
  Car driving

  ```