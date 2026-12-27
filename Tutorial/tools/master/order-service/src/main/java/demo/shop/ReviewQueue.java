package demo.shop;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;

import io.micrometer.core.instrument.Gauge;⟦06⟧
import io.micrometer.core.instrument.MeterRegistry;⟦06⟧
import io.micrometer.tracing.Span;⟦12⟧
import io.micrometer.tracing.Tracer;⟦12⟧
import io.micrometer.tracing.propagation.Propagator;⟦12⟧
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * A small queue in memory, in place of RabbitMQ or Kafka.
 * The important part: the trace ID travels inside the message headers.⟦12⟧
 */
@Component
public class ReviewQueue {

    record Message(String text, Map<String, String> headers) {}

    private static final Logger log = LoggerFactory.getLogger(ReviewQueue.class);

    private final BlockingQueue<Message> queue = new LinkedBlockingQueue<>();
    private final Tracer tracer;⟦12⟧
    private final Propagator propagator;⟦12⟧
    private final ShopMetrics metrics;⟦06⟧
    private final RestClient assistant;

    ReviewQueue(RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {⟦-06⟧
    ReviewQueue(ShopMetrics metrics, MeterRegistry registry,⟦06-12⟧
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {⟦06-12⟧
    ReviewQueue(Tracer tracer, Propagator propagator, ShopMetrics metrics, MeterRegistry registry,⟦12⟧
                RestClient.Builder http, @Value("${assistant.url:http://127.0.0.1:8000}") String assistantUrl) {⟦12⟧
        this.tracer = tracer;⟦12⟧
        this.propagator = propagator;⟦12⟧
        this.metrics = metrics;⟦06⟧
        this.assistant = http.baseUrl(assistantUrl).build(); // this builder also passes the trace on
        Gauge.builder("shop.queue.size", queue, BlockingQueue::size).register(registry);⟦06⟧
        Thread.ofPlatform().daemon().name("review-worker").start(this::work);
    }

    void publish(String text) {
        Map<String, String> headers = new HashMap<>();
        queue.add(new Message(text, headers));⟦-12⟧
        Span span = tracer.nextSpan().name("publish review").start();⟦12⟧
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {⟦12⟧
            // Write the trace ID into the message (a header called "traceparent")⟦12⟧
            propagator.inject(span.context(), headers, Map::put);⟦12⟧
            queue.add(new Message(text, headers));⟦12⟧
        } finally {⟦12⟧
            span.end();⟦12⟧
        }⟦12⟧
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
        // Read the trace ID back, so this work joins the same trace⟦12⟧
        Span span = propagator.extract(message.headers(), Map::get).name("check review").start();⟦12⟧
        try (Tracer.SpanInScope scope = tracer.withSpan(span)) {⟦12⟧
        try {⟦-12⟧
            assistant.post().uri("/ai/review-check").body(Map.of("text", message.text())).retrieve().toBodilessEntity();
            metrics.message("checked");⟦06⟧
            log.info("Review checked");
        } catch (RuntimeException e) {
            span.error(e);⟦12⟧
            metrics.message("failed");⟦06⟧
            log.warn("Review check failed: {}", e.getMessage());
        } finally {⟦12⟧
            span.end();⟦12⟧
        }
    }
}
