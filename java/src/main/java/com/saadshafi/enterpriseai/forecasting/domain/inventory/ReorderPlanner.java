package com.saadshafi.enterpriseai.forecasting.domain.inventory;

import java.util.List;

/**
 * Turns a demand forecast into an inventory decision: safety stock, reorder point and the
 * quantity to order now. Uncertainty comes from the forecast's prediction interval.
 */
public final class ReorderPlanner {

    public record Plan(double leadTimeDemand, double safetyStock, double reorderPoint,
            double orderQuantity, boolean reorderNow) {
    }

    /** z-score for the requested cycle service level (normal approximation). */
    static double zFor(double serviceLevel) {
        if (serviceLevel <= 0.5 || serviceLevel >= 1.0) {
            throw new IllegalArgumentException("serviceLevel must be in (0.5, 1.0)");
        }
        // Acklam-style rational approximation of the inverse normal CDF (upper region)
        double p = 1 - serviceLevel;
        double t = Math.sqrt(-2 * Math.log(p));
        return t - (2.515517 + 0.802853 * t + 0.010328 * t * t)
                / (1 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t * t * t);
    }

    public Plan plan(List<Double> dailyForecast, List<Double> upper80, int leadTimeDays, double onHand,
            double onOrder, double serviceLevel) {
        if (dailyForecast.isEmpty() || dailyForecast.size() != upper80.size()) {
            throw new IllegalArgumentException("forecast and interval must be non-empty and aligned");
        }
        if (leadTimeDays < 1 || leadTimeDays > dailyForecast.size()) {
            throw new IllegalArgumentException("lead time must be within the forecast horizon");
        }
        if (onHand < 0 || onOrder < 0) {
            throw new IllegalArgumentException("stock cannot be negative");
        }
        double demand = 0;
        double variance = 0;
        for (int i = 0; i < leadTimeDays; i++) {
            demand += dailyForecast.get(i);
            // the 80% upper bound sits ~1.2816 standard deviations above the mean
            double sigma = Math.max(upper80.get(i) - dailyForecast.get(i), 0) / 1.2816;
            variance += sigma * sigma;
        }
        double safety = zFor(serviceLevel) * Math.sqrt(variance);
        double reorderPoint = demand + safety;
        double position = onHand + onOrder;
        boolean reorder = position <= reorderPoint;
        double quantity = reorder ? Math.ceil(reorderPoint - position + demand) : 0.0;
        return new Plan(demand, safety, reorderPoint, quantity, reorder);
    }
}
