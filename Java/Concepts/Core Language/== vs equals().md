---
tags:
  - java
  - java/core
  - oca
type: concept
---

# The == operator vs the equals() method

**Question:**  
What's the difference between the `==` operator and the `equals` method in Java?

**Answer:**  
The `==` operator checks whether two object references point to the exact same instance in memory. The `equals` method, by default, behaves like `==` (unless overridden) and checks for reference equality. However, it is often overridden in custom classes to compare the values (state) of objects rather than their memory addresses.

**Usage Code Example:**
```java
public class EqualsDemo {
    public static void main(String[] args) {
        // Using String, which overrides equals to compare value
        String s1 = new String("Hello");
        String s2 = new String("Hello");
        System.out.println("Using '==': " + (s1 == s2));         // false: different instances
        System.out.println("Using equals(): " + s1.equals(s2));    // true: same content

        // Custom class without overriding equals (default behavior: reference equality)
        Person p1 = new Person("Alice");
        Person p2 = new Person("Alice");
        System.out.println("Person '==': " + (p1 == p2));          // false
        System.out.println("Person equals(): " + p1.equals(p2));     // false

        // Custom class with overridden equals to compare object values
        PersonOverridden p3 = new PersonOverridden("Bob");
        PersonOverridden p4 = new PersonOverridden("Bob");
        System.out.println("PersonOverridden equals(): " + p3.equals(p4)); // true
    }
}

class Person {
    String name;
    Person(String name) {
        this.name = name;
    }
}

class PersonOverridden {
    String name;
    PersonOverridden(String name) {
        this.name = name;
    }
    
    @Override
    public boolean equals(Object obj) {
        if (this == obj) return true;
        if (!(obj instanceof PersonOverridden)) return false;
        PersonOverridden other = (PersonOverridden) obj;
        return this.name.equals(other.name);
    }
}
````

**Example Input/Output:**

- **Input:** Run the `main` method.
- **Output:**
    
    ```
    Using '==': false
    Using equals(): true
    Person '==': false
    Person equals(): false
    PersonOverridden equals(): true
    ```