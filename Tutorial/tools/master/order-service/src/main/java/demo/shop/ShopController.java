package demo.shop;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;

import io.micrometer.observation.Observation;⟦10⟧
import io.micrometer.observation.ObservationRegistry;⟦10⟧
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
    private final ShopMetrics metrics;⟦06⟧
    private final ReviewQueue reviews;⟦04⟧
    private final ObservationRegistry observations;⟦10⟧

    ShopController(JdbcTemplate db) {⟦-04⟧
    ShopController(JdbcTemplate db, ReviewQueue reviews) {⟦04-06⟧
    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews) {⟦06-10⟧
    ShopController(JdbcTemplate db, ShopMetrics metrics, ReviewQueue reviews, ObservationRegistry observations) {⟦10⟧
        this.db = db;
        this.metrics = metrics;⟦06⟧
        this.reviews = reviews;⟦04⟧
        this.observations = observations;⟦10⟧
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
        metrics.refund();⟦06⟧
        return Map.of("orderId", orderId, "status", "REFUNDED");
    }

    /** item=webcam is out of stock. fail=true makes the pretend bank say no. */
    @PostMapping("/checkout")
    Map<String, Object> checkout(@RequestParam String item, @RequestParam(defaultValue = "false") boolean fail) {
        Integer stock = db.queryForObject("select stock from product where name = ?", Integer.class, item);
        if (stock == null || stock == 0) {
            metrics.checkout("out_of_stock");⟦06⟧
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Out of stock");
        }
        pay(fail);⟦-06⟧
        metrics.paymentTimer().record(() -> pay(fail));⟦06-10⟧
        // Our own span: "payment" shows up as one bar in the trace⟦10⟧
        Observation.createNotStarted("payment", observations)⟦10⟧
                .lowCardinalityKeyValue("method", "pretend-bank")⟦10⟧
                .observe(() -> metrics.paymentTimer().record(() -> pay(fail)));⟦10⟧
        db.update("update product set stock = stock - 1 where name = ?", item);
        db.update("insert into orders(item, status) values (?, 'PLACED')", item);
        metrics.checkout("success");⟦06⟧
        return Map.of("item", item, "status", "PLACED");
    }

    private void pay(boolean fail) {
        try {
            Thread.sleep(ThreadLocalRandom.current().nextInt(80, 300));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        if (fail) {
            metrics.checkout("payment_failed");⟦06⟧
            throw new ResponseStatusException(HttpStatus.PAYMENT_REQUIRED, "Payment failed");
        }
    }
⟦04⟧
    /** Puts a review on the queue. A worker checks it later. */⟦04⟧
    @PostMapping("/reviews")⟦04⟧
    Map<String, Object> review(@RequestParam String text) {⟦04⟧
        reviews.publish(text);⟦04⟧
        return Map.of("status", "queued");⟦04⟧
    }⟦04⟧
}
