package com.saadshafi.enterpriseai.forecasting.domain.port.out;

import com.saadshafi.enterpriseai.forecasting.domain.model.Prediction;
import com.saadshafi.enterpriseai.forecasting.domain.model.ForecastRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(ForecastRequest request);
}
