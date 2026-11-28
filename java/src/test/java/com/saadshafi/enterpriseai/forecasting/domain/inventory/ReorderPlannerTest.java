package com.saadshafi.enterpriseai.forecasting.domain.inventory;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.within;

import java.util.List;
import org.junit.jupiter.api.Test;

class ReorderPlannerTest {

    private final ReorderPlanner planner = new ReorderPlanner();

    @Test
    void zScoreMatchesNormalTable() {
        assertThat(ReorderPlanner.zFor(0.95)).isCloseTo(1.645, within(0.01));
        assertThat(ReorderPlanner.zFor(0.99)).isCloseTo(2.326, within(0.01));
    }

    @Test
    void reordersWhenStockBelowReorderPoint() {
        var plan = planner.plan(List.of(10.0, 10.0, 10.0), List.of(12.0, 12.0, 12.0), 3, 5, 0, 0.95);
        assertThat(plan.leadTimeDemand()).isEqualTo(30.0);
        assertThat(plan.safetyStock()).isPositive();
        assertThat(plan.reorderNow()).isTrue();
        assertThat(plan.orderQuantity()).isGreaterThan(25);
    }

    @Test
    void noOrderWhenWellStocked() {
        var plan = planner.plan(List.of(10.0, 10.0), List.of(11.0, 11.0), 2, 500, 0, 0.9);
        assertThat(plan.reorderNow()).isFalse();
        assertThat(plan.orderQuantity()).isZero();
    }

    @Test
    void validatesInput() {
        assertThatThrownBy(() -> planner.plan(List.of(1.0), List.of(1.0), 2, 0, 0, 0.9))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> ReorderPlanner.zFor(0.4)).isInstanceOf(IllegalArgumentException.class);
    }
}
