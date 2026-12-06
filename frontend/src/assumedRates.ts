// The preventable figure is not measured: it is each root cause's dollars times
// an assumed prevention share. The shares live in src/pipeline/roadmap.py; this
// JSON mirrors them for display and tests/test_assumed_rates_display.py keeps
// the two equal.
import rates from "./assumedRates.json";

export function assumedRatesText(): string {
  return rates.groups
    .map((g) => `${Math.round(g.rate * 100)}% of ${g.label}`)
    .join(", ");
}

// AUC as "about N pairs in 10", read from the measured value.
export function aucInTen(auc: number): number {
  return Math.round(auc * 10);
}
