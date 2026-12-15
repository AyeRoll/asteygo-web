import { describe, expect, it } from "vitest";
import { formatDateRange, initials } from "./format";

describe("formatDateRange", () => {
  it("formats dates in the same month compactly", () => {
    expect(formatDateRange("2027-06-10", "2027-06-14")).toBe("Jun 10–14");
  });

  it("formats ranges across months", () => {
    expect(formatDateRange("2027-06-30", "2027-07-02")).toBe("Jun 30 – Jul 2");
  });
});

it("creates initials from a traveler's name", () => {
  expect(initials("Maya Chen")).toBe("MC");
  expect(initials("Amara")).toBe("A");
});
