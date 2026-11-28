package com.saadshafi.enterpriseai.forecasting.adapter.in.web;

import com.saadshafi.enterpriseai.forecasting.domain.inventory.ReorderPlanner;
import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.PositiveOrZero;
import jakarta.validation.constraints.Size;
import java.util.List;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/forecasts")
public class ReorderController {

    private final ReorderPlanner planner = new ReorderPlanner();

    @PostMapping("/reorder-plan")
    public ReorderPlanner.Plan plan(@Valid @RequestBody PlanRequest body) {
        return planner.plan(body.forecast(), body.upper80(), body.leadTimeDays(), body.onHand(), body.onOrder(),
                body.serviceLevel());
    }

    public record PlanRequest(
            @NotEmpty @Size(max = 365) List<@PositiveOrZero Double> forecast,
            @NotEmpty @Size(max = 365) List<@PositiveOrZero Double> upper80,
            @Min(1) @Max(365) int leadTimeDays,
            @PositiveOrZero double onHand,
            @PositiveOrZero double onOrder,
            @DecimalMin("0.51") @DecimalMax("0.999") double serviceLevel) {
    }
}
