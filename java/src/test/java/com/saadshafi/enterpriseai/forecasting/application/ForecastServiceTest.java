package com.saadshafi.enterpriseai.forecasting.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.forecasting.domain.model.Prediction;
import com.saadshafi.enterpriseai.forecasting.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastResult;
import com.saadshafi.enterpriseai.forecasting.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ForecastServiceTest {

    private final List<ForecastResult> audited = new ArrayList<>();

    private ForecastService serviceReturning(double score) {
        return new ForecastService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        ForecastResult result = serviceReturning(0.93).analyze(new ForecastRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        ForecastResult result = serviceReturning(0.1).analyze(new ForecastRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
