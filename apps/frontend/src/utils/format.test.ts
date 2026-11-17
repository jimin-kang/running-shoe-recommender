// Runtime validation coverage for: shoe specification formatting
import { describe, expect, it } from "vitest";
import { formatRideSpec, formatSpec } from "@/utils/format";

describe("formatSpec", () => {
  it("adds the unit to numeric values", () => {
    expect(formatSpec(260, "g")).toBe("260 g");
  });

  it("formats missing values as N/A", () => {
    expect(formatSpec(null, "mm")).toBe("N/A");
  });
});

describe("formatRideSpec", () => {
  it("capitalizes the first letter", () => {
    expect(formatRideSpec("medium")).toBe("Medium");
  });

  it("formats missing values as N/A", () => {
    expect(formatRideSpec(null)).toBe("N/A");
  });
});
