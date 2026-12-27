package demo.shop;

import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import org.springframework.stereotype.Component;

/** Our own numbers. Spring already counts web requests, memory and database connections. */
@Component
public class ShopMetrics {

    private final MeterRegistry registry;

    ShopMetrics(MeterRegistry registry) {
        this.registry = registry;
    }

    /** Shows as shop_checkouts_total{result="..."} */
    void checkout(String result) {
        registry.counter("shop.checkouts", "result", result).increment();
    }

    void refund() {
        registry.counter("shop.refunds").increment();
    }

    /** Shows as shop_payment_seconds_count, _sum and _bucket */
    Timer paymentTimer() {
        return Timer.builder("shop.payment").publishPercentileHistogram().register(registry);
    }

    /** Shows as shop_messages_total{outcome="..."} */
    void message(String outcome) {
        registry.counter("shop.messages", "outcome", outcome).increment();
    }
}
