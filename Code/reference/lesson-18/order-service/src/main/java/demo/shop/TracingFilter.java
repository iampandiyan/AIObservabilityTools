package demo.shop;

import io.micrometer.observation.ObservationPredicate;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.server.observation.ServerRequestObservationContext;

/** Leaves out the noise: Prometheus and health checks would fill Tempo with useless traces. */
@Configuration
class TracingFilter {

    @Bean
    ObservationPredicate noActuatorTraces() {
        return (name, context) -> !(context instanceof ServerRequestObservationContext web
                && web.getCarrier().getRequestURI().startsWith("/actuator"));
    }
}
