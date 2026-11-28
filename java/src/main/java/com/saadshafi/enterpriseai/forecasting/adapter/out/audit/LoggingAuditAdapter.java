package com.saadshafi.enterpriseai.forecasting.adapter.out.audit;

import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastResult;
import com.saadshafi.enterpriseai.forecasting.domain.port.out.AuditPort;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Audit adapter writing structured log lines with masked identifiers.
 * Roadmap: replace with an append-only event store (Event Sourcing + Outbox).
 */
@Component
public class LoggingAuditAdapter implements AuditPort {

    private static final Logger AUDIT = LoggerFactory.getLogger("AUDIT");

    @Override
    public void record(ForecastRequest request, ForecastResult result) {
        AUDIT.info("decision subject={} riskLevel={} score={} model={}",
                mask(request.subjectId()), result.riskLevel(), result.score(), result.modelVersion());
    }

    static String mask(String id) {
        if (id.length() <= 4) {
            return "****";
        }
        return "*".repeat(id.length() - 4) + id.substring(id.length() - 4);
    }
}
