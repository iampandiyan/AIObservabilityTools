# 02. The order service: a normal API with no monitoring

**Role hat: Java Engineer.** Work in your own folder. The reference solution is in `Code\reference\lesson-02`. Open it only when you are stuck.

**End state of this lesson:** one Spring Boot service on port 8081, with an in-memory database and dummy data. **No Prometheus, no Tempo, no Grafana yet.**

## 1. Goal and time box

**60 minutes** (35 typing, 25 running and reading). After this lesson you can:

- Build a Spring Boot service from an empty folder.
- Run it and call it with `curl.exe`.
- Cause each failure on purpose (404, 409, 402). Later you will watch these in the tools.

## 2. Why it matters

You will add monitoring to an application that already works. That is what happens at work. Building it plain first shows you exactly which lines monitoring adds.

## 3. Concepts explained

![The order service](images/order-service.png)

| Word | Meaning |
|---|---|
| Endpoint | An address the service answers, such as `GET /wallet` |
| H2 | A database that lives in the program's memory and starts empty each time |
| Status code | 200 worked, 404 not found, 409 not possible now, 402 payment failed |

## 4. Setup steps

**1. Create your folder** and open PowerShell in it:

```powershell
New-Item -ItemType Directory -Force C:\obs-handson
cd C:\obs-handson
```

**2. Say where the course is.** **Change** the path to where the project is on your laptop:

```powershell
$REF = "C:\obs\Code\reference\lesson-02"
```

**3. Check Java:**

```powershell
java -version
```

**Check:** a line containing `21`. **Stuck?** If Java is missing and you ran `setup.bat` in lesson 01, use that copy (change `C:\obs`):

```powershell
$env:JAVA_HOME = "C:\obs\Code\demo\tools\jdk"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
```

These two settings last until you close the window.

### Files to copy or create, in order

| # | File | Copy or new | Why |
|---|---|---|---|
| 1 | `mvnw.cmd`, `mvnw`, `.mvn\` | **copy** | Maven wrapper: builds Java without installing Maven |
| 2 | `.gitignore` | **copy** | Keeps built files out of Git |
| 3 | `order-service\pom.xml` | **new** | The libraries the service needs |
| 4 | `order-service\src\main\resources\application.properties` | **new** | Name, port, database |
| 5 | `order-service\src\main\resources\schema.sql`, `data.sql` | **new** | Tables and dummy data |
| 6 | `...\java\demo\shop\OrderServiceApplication.java` | **new** | The start of the program |
| 7 | `...\java\demo\shop\ShopController.java` | **new** | The endpoints |

## 5. Step by step

### Step 1. Copy the build wrapper

**Run:**

```powershell
Copy-Item "$REF\mvnw.cmd", "$REF\mvnw", "$REF\.gitignore" .
Copy-Item -Recurse "$REF\.mvn" .
.\mvnw.cmd -v
```

**Check:** the first line starts with `Apache Maven 3.9.16`, and a later line says `Java version: 21`. The first run downloads Maven.

### Step 2. The libraries

**Do:** create the folders, then the file.

```powershell
New-Item -ItemType Directory -Force order-service\src\main\java\demo\shop, order-service\src\main\resources
```

**File:** `order-service/pom.xml`
```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.1.2</version>
  </parent>
  <groupId>demo</groupId>
  <artifactId>order-service</artifactId>
  <version>1.0.0</version>
  <properties><java.version>21</java.version></properties>
  <dependencies>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-webmvc</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-restclient</artifactId></dependency>
    <dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-jdbc</artifactId></dependency>
    <dependency><groupId>com.h2database</groupId><artifactId>h2</artifactId><scope>runtime</scope></dependency>
  </dependencies>
  <build>
    <finalName>order-service</finalName>
    <plugins>
      <plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>
    </plugins>
  </build>
</project>
```

**Why:** the parent fixes all library versions. `webmvc` answers web requests, `restclient` calls other services (used in lesson 04), `jdbc` and `h2` give the database.
**Change for your project:** `groupId`, `artifactId`.

### Step 3. The settings

**File:** `order-service/src/main/resources/application.properties`
```properties
spring.application.name=order-service
server.port=8081
server.address=127.0.0.1

# Database inside the program. It starts empty each time.
spring.datasource.url=jdbc:h2:mem:shop
```

**Why:** the name appears later in dashboards and traces. `127.0.0.1` means only your laptop can call it.
**Change for your project:** the name and port.

### Step 4. Tables and dummy data

**File:** `order-service/src/main/resources/schema.sql`
```sql
create table product (name varchar(40) primary key, price int, stock int);
create table orders (id int auto_increment primary key, item varchar(40), status varchar(20));
```

**File:** `order-service/src/main/resources/data.sql`
```sql
insert into product values ('keyboard', 1500, 1000000), ('mouse', 700, 1000000), ('headphones', 2500, 1000000), ('webcam', 3000, 0);
insert into orders(item, status) values ('keyboard', 'SHIPPED'), ('mouse', 'DELIVERED');
```

**Why:** Spring runs both files at start. The webcam has stock 0, so you can cause "out of stock".

### Step 5. The start of the program

**File:** `order-service/src/main/java/demo/shop/OrderServiceApplication.java`
```java
package demo.shop;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class OrderServiceApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrderServiceApplication.class, args);
    }
}
```

### Step 6. The endpoints

**File:** `order-service/src/main/java/demo/shop/ShopController.java`
```java
package demo.shop;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** The shop's addresses. All data is dummy data. */
@RestController
@CrossOrigin(origins = "http://127.0.0.1:8000")
public class ShopController {

    private final JdbcTemplate db;

    ShopController(JdbcTemplate db) {
        this.db = db;
    }

    @GetMapping("/orders/{id}")
    Map<String, Object> order(@PathVariable int id) {
        List<Map<String, Object>> rows = db.queryForList("select id, item, status from orders where id = ?", id);
        if (rows.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "No such order");
        }
        return rows.getFirst();
    }

    @GetMapping("/products")
    List<Map<String, Object>> products(@RequestParam(defaultValue = "") String q) {
        return db.queryForList("select name, price, stock from product where name like ?", "%" + q + "%");
    }

    @GetMapping("/wallet")
    Map<String, Object> wallet() {
        return Map.of("balance", 2400);
    }

    @PostMapping("/refunds")
    Map<String, Object> refund(@RequestParam int orderId) {
        db.update("update orders set status = 'REFUNDED' where id = ?", orderId);
        return Map.of("orderId", orderId, "status", "REFUNDED");
    }

    /** item=webcam is out of stock. fail=true makes the pretend bank say no. */
    @PostMapping("/checkout")
    Map<String, Object> checkout(@RequestParam String item, @RequestParam(defaultValue = "false") boolean fail) {
        Integer stock = db.queryForObject("select stock from product where name = ?", Integer.class, item);
        if (stock == null || stock == 0) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Out of stock");
        }
        pay(fail);
        db.update("update product set stock = stock - 1 where name = ?", item);
        db.update("insert into orders(item, status) values (?, 'PLACED')", item);
        return Map.of("item", item, "status", "PLACED");
    }

    private void pay(boolean fail) {
        try {
            Thread.sleep(ThreadLocalRandom.current().nextInt(80, 300));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        if (fail) {
            throw new ResponseStatusException(HttpStatus.PAYMENT_REQUIRED, "Payment failed");
        }
    }
}
```

**Why, piece by piece:**

- `@RestController`: methods answer web requests with JSON.
- `JdbcTemplate` runs SQL. Spring gives it to the constructor.
- `@CrossOrigin`: lets the shop page on port 8000 call this service from the browser.
- `pay` waits 80 to 300 milliseconds, like a bank. Later you will see that wait as a bar in a trace.

**Run:**

```powershell
.\mvnw.cmd -q -f order-service\pom.xml -DskipTests package
```

**Check:** no error lines, and the file `order-service\target\order-service.jar` exists. The first build takes a few minutes.
**Stuck?** `package demo.shop does not exist` or `cannot find symbol`: check the folder names and the first line of each Java file.

### Step 7. Run it

```powershell
java -jar order-service\target\order-service.jar
```

**Check:** the log ends with `Tomcat started on port 8081` and `Started OrderServiceApplication`.
**Stuck?** `Port 8081 was already in use`: the demo is still running. Go to `Code\demo` and run `.\stop.bat`.

### Step 8. Call it

Open a **second** PowerShell window. Use `curl.exe`, not `curl`.

```powershell
curl.exe -s http://127.0.0.1:8081/orders/1
curl.exe -s "http://127.0.0.1:8081/products?q=key"
curl.exe -s http://127.0.0.1:8081/wallet
curl.exe -s -X POST "http://127.0.0.1:8081/checkout?item=keyboard"
```

**Check** (the order of the fields may differ):

```text
{"ID":1,"ITEM":"keyboard","STATUS":"SHIPPED"}
[{"NAME":"keyboard","PRICE":1500,"STOCK":1000000}]
{"balance":2400}
{"status":"PLACED","item":"keyboard"}
```

Now cause each failure:

```powershell
curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:8081/orders/99
curl.exe -s -o NUL -w "%{http_code}`n" -X POST "http://127.0.0.1:8081/checkout?item=webcam"
curl.exe -s -o NUL -w "%{http_code}`n" -X POST "http://127.0.0.1:8081/checkout?item=mouse&fail=true"
```

**Check:** `404`, `409`, `402`. Stop the service with **Ctrl+C** in the first window.

## 6. Common mistakes

| Mistake | Symptom |
|---|---|
| Java file in the wrong folder | `cannot find symbol` |
| `curl` in place of `curl.exe` | A PowerShell error about parameters |
| No quotes around an address with `&` | PowerShell error: the ampersand is not allowed |
| Demo still running | `Port 8081 was already in use` |

## 7. Production issues and design notes

- Data in memory is lost at restart. Real services use a real database.
- There is no sign-in here. A real service must have it.

## 8. Architect lens

Nothing here knows about monitoring. In lessons 06 and 10 you will add it with a few lines and two libraries. If monitoring needed large changes to business code, people would not add it.

**Exercise (10 min).** Add a `GET /products/count` endpoint that returns the number of products. Which line of SQL did you write?

## 9. Self-check quiz

1. Why does a webcam checkout give 409?
2. What does the Maven wrapper save you from?
3. Why `127.0.0.1` in the settings?

<details><summary>Answers</summary>

1. Its stock is 0.
2. Installing Maven.
3. Only your own laptop can call the service.

</details>

## 10. Interview Q&A

- **"Would you add monitoring from the first day?"** At work, yes. Here it comes second so you can see exactly what it adds.

## 11. Recap

A plain service on 8081 with five endpoints and three clear failures.

**Next:** lesson 03 writes the AI assistant in Python. It will call these endpoints.
