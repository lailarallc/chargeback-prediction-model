import { describe, expect, it } from "vitest";
import summary from "../public/json/summary.json";
import { aucInTen, assumedRatesText } from "./assumedRates";

describe("assumed rates beside the preventable estimate", () => {
  it("lists every assumed rate", () => {
    expect(assumedRatesText()).toBe(
      "80% of data errors, 70% of logistics and ship-notice timing, 60% of pricing, 20% of legitimate charges",
    );
  });
});

describe("AUC sentence", () => {
  it("reads the committed AUC as about 7 in 10", () => {
    expect(aucInTen(summary.model_auc)).toBe(7);
  });
});
