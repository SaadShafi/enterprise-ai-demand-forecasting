package com.saadshafi.enterpriseai.forecasting.domain.port.in;

import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeForecastUseCase {

    ForecastResult analyze(ForecastRequest request);
}
