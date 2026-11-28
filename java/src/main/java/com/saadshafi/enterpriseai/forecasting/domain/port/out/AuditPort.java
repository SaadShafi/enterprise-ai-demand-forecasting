package com.saadshafi.enterpriseai.forecasting.domain.port.out;

import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(ForecastRequest request, ForecastResult result);
}
