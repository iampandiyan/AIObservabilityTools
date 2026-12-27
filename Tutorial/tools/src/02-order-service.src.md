# 02. Build the order service

**Objective:** build a Java service on port 8081 with an in-memory database and sample data. Monitoring is added in later lessons.

![Order service](images/order-service.png)

## Prerequisites

| Item | Requirement | Check |
|---|---|---|
| Java | Version 21 | `java -version` |
| Project location | `COURSE` set (lesson 01, step 1) | `echo $env:COURSE` |
| Port 8081 | Not in use | The demo from lesson 01 is stopped |

If `java -version` fails and you completed lesson 01, run these in your terminal:

```powershell
$env:JAVA_HOME = "$env:COURSE\demo\tools\jdk"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
```

**To create a file**, run `notepad` with the file path, answer **Yes**, paste the code and save:

```powershell
notepad order-service\pom.xml
```

## Files

| Step | File | Action |
|---|---|---|
| 1 | `mvnw.cmd`, `mvnw`, `.mvn\`, `.gitignore` | Copy |
| 2 | `order-service\pom.xml` | Create |
| 3 | `application.properties` | Create |
| 4 | `schema.sql`, `data.sql` | Create |
| 5 | `OrderServiceApplication.java` | Create |
| 6 | `ShopController.java` | Create |

## Steps

### Step 1. Create the project folder and copy the build tool

The Maven wrapper (`mvnw`) builds Java projects without installing Maven.

```powershell
New-Item -ItemType Directory -Force C:\obs-handson
cd C:\obs-handson
$REF = "$env:COURSE\reference\lesson-02"
Copy-Item "$REF\mvnw.cmd", "$REF\mvnw", "$REF\.gitignore" .
Copy-Item -Recurse "$REF\.mvn" .
.\mvnw.cmd -v
```

**Expected result:** `Apache Maven 3.9.16` and `Java version: 21`. The first run downloads Maven.
**If it fails:** `JAVA_HOME` error: see Prerequisites.

### Step 2. Define the libraries

```powershell
New-Item -ItemType Directory -Force order-service\src\main\java\demo\shop, order-service\src\main\resources
```

{{file:lesson-02:order-service/pom.xml}}

| Library | Purpose |
|---|---|
| `webmvc` | Handles web requests |
| `restclient` | Calls other services (lesson 04) |
| `jdbc`, `h2` | In-memory database |

**Run:**

```powershell
.\mvnw.cmd -q -f order-service\pom.xml validate
```

**Expected result:** no output.
**If it fails:** `Non-parseable POM`: copy the whole file again.

### Step 3. Add the settings

{{file:lesson-02:order-service/src/main/resources/application.properties}}

**Run:**

```powershell
Select-String server.port order-service\src\main\resources\application.properties
```

**Expected result:** a line with `server.port=8081`.

### Step 4. Add the tables and sample data

{{file:lesson-02:order-service/src/main/resources/schema.sql}}

{{file:lesson-02:order-service/src/main/resources/data.sql}}

The webcam has stock `0`. It is used to test "out of stock".

**Run:**

```powershell
Get-ChildItem order-service\src\main\resources -Name
```

**Expected result:** `application.properties`, `data.sql`, `schema.sql`.

### Step 5. Create the application class

{{file:lesson-02:order-service/src/main/java/demo/shop/OrderServiceApplication.java}}

**Run:**

```powershell
.\mvnw.cmd -q -f order-service\pom.xml compile
```

**Expected result:** no output. The first run downloads the libraries.
**If it fails:** check the folder names and the `package` line.

### Step 6. Create the endpoints

{{file:lesson-02:order-service/src/main/java/demo/shop/ShopController.java}}

| Code | Purpose |
|---|---|
| `@RestController` | Methods answer web requests with JSON |
| `JdbcTemplate` | Runs SQL statements |
| `@CrossOrigin` | Allows the shop page on port 8000 to call this service |
| `pay` | Waits 80 to 300 ms to simulate a bank |

**Run:**

```powershell
.\mvnw.cmd -q -f order-service\pom.xml -DskipTests package
```

**Expected result:** no errors, and `order-service\target\order-service.jar` exists.
**If it fails:** `cannot find symbol`: copy the whole file again.

### Step 7. Start the service

```powershell
java -jar order-service\target\order-service.jar
```

**Expected result:** `Tomcat started on port 8081` and `Started OrderServiceApplication`.
**If it fails:** `Port 8081 was already in use`: stop the demo (lesson 01, step 14). If you used `start.bat`, run `.\stop.bat` in `Code\demo`.

### Step 8. Call the service

In a second terminal:

```powershell
curl.exe -s http://127.0.0.1:8081/orders/1
curl.exe -s "http://127.0.0.1:8081/products?q=key"
curl.exe -s http://127.0.0.1:8081/wallet
curl.exe -s -X POST "http://127.0.0.1:8081/checkout?item=keyboard"
```

**Expected result** (field order may differ):

```text
{"ID":1,"ITEM":"keyboard","STATUS":"SHIPPED"}
[{"NAME":"keyboard","PRICE":1500,"STOCK":1000000}]
{"balance":2400}
{"status":"PLACED","item":"keyboard"}
```

### Step 9. Test the failures

```powershell
curl.exe -s -o NUL -w "%{http_code}`n" http://127.0.0.1:8081/orders/99
curl.exe -s -o NUL -w "%{http_code}`n" -X POST "http://127.0.0.1:8081/checkout?item=webcam"
curl.exe -s -o NUL -w "%{http_code}`n" -X POST "http://127.0.0.1:8081/checkout?item=mouse&fail=true"
```

**Expected result:**

| Output | Meaning |
|---|---|
| `404` | Order not found |
| `409` | Out of stock |
| `402` | Payment failed |

Press **Ctrl+C** in the first terminal to stop the service.

## Verify

- [ ] The build finishes without errors
- [ ] The four calls in step 8 return data
- [ ] Step 9 returns `404`, `409`, `402`

To compare a file with the reference:

```powershell
fc.exe order-service\pom.xml "$env:COURSE\reference\lesson-02\order-service\pom.xml"
```

`no differences encountered` means they match.

## Adapt to your project

| Value | Where |
|---|---|
| `groupId`, `artifactId` | `pom.xml` |
| Service name and port | `application.properties` |

**Next:** 03. Build the AI assistant (coming).
