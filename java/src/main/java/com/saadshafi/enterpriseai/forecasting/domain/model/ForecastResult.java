package com.saadshafi.enterpriseai.forecasting.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record ForecastResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public ForecastResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
