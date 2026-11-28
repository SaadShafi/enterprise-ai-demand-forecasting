package com.saadshafi.enterpriseai.forecasting.application;

import com.saadshafi.enterpriseai.forecasting.domain.model.Prediction;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastResult;
import com.saadshafi.enterpriseai.forecasting.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.forecasting.domain.port.in.AnalyzeForecastUseCase;
import com.saadshafi.enterpriseai.forecasting.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.forecasting.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class ForecastService implements AnalyzeForecastUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public ForecastService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public ForecastResult analyze(ForecastRequest request) {
        Prediction prediction = inference.predict(request);
        ForecastResult result = new ForecastResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
