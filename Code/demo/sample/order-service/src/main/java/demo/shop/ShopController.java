package demo.shop;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

import io.micrometer.observation.Observation;
import io.micrometer.observation.ObservationRegistry;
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
    private final ShopMetrics metrics;
    private final ReviewQueue reviews;
    private final ObservationRegistry observations;

    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews, ObservationRegistry observations) {
        this.db = db;
        this.metrics = metrics;
        this.reviews = reviews;
        this.observations = observations;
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
        metrics.refund();
        return Map.of("orderId", orderId, "status", "REFUNDED");
    }

    /** item=webcam is out of stock. fail=true makes the pretend bank say no. */
    @PostMapping("/checkout")
    Map<String, Object> checkout(@RequestParam String item, @RequestParam(defaultValue = "false") boolean fail) {
        Integer stock = db.queryForObject("select stock from product where name = ?", Integer.class, item);
        if (stock == null || stock == 0) {
            metrics.checkout("out_of_stock");
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Out of stock");
        }
        // Our own span: "payment" shows up as one bar in the trace
        Observation.createNotStarted("payment", observations)
                .lowCardinalityKeyValue("method", "pretend-bank")
                .observe(() -> metrics.paymentTimer().record(() -> pay(fail)));
        db.update("update product set stock = stock - 1 where name = ?", item);
        db.update("insert into orders(item, status) values (?, 'PLACED')", item);
        metrics.checkout("success");
        return Map.of("item", item, "status", "PLACED");
    }

    private void pay(boolean fail) {
        try {
            Thread.sleep(ThreadLocalRandom.current().nextInt(80, 300));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        if (fail) {
            metrics.checkout("payment_failed");
            throw new ResponseStatusException(HttpStatus.PAYMENT_REQUIRED, "Payment failed");
        }
    }

    /** Puts a review on the queue. A worker checks it later. */
    @PostMapping("/reviews")
    Map<String, Object> review(@RequestParam String text) {
        reviews.publish(text);
        return Map.of("status", "queued");
    }
}
