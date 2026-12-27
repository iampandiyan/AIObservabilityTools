package demo.shop;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;

import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * A small queue in memory, in place of RabbitMQ or Kafka.
 */
@Component
public class ReviewQueue {

    record Message(String text, Map<String, String> headers) {}

    private static final Logger log = LoggerFactory.getLogger(ReviewQueue.class);

    private final BlockingQueue<Message> queue = new LinkedBlockingQueue<>();
    private final ShopMetrics metrics;
    private final RestClient assistant;

    ReviewQueue(ShopMetrics metrics, MeterRegistry registry,
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {
        this.metrics = metrics;
        this.assistant = http.baseUrl(assistantUrl).build(); // this builder also passes the trace on
        Gauge.builder("shop.queue.size", queue, BlockingQueue::size).register(registry);
        Thread.ofPlatform().daemon().name("review-worker").start(this::work);
    }

    void publish(String text) {
        Map<String, String> headers = new HashMap<>();
        queue.add(new Message(text, headers));
    }

    private void work() {
        while (true) {
            try {
                handle(queue.take());
                Thread.sleep(700); // a slow worker, so you can see the queue grow
            } catch (InterruptedException e) {
                return;
            }
        }
    }

    private void handle(Message message) {
        try {
            assistant.post().uri("/ai/review-check").body(Map.of("text", message.text())).retrieve().toBodilessEntity();
            metrics.message("checked");
            log.info("Review checked");
        } catch (RuntimeException e) {
            metrics.message("failed");
            log.warn("Review check failed: {}", e.getMessage());
        }
    }
}
