/** @file Turning API values into text to show. */

/** A value as text: empty when missing, lists joined by commas, objects as JSON. */
export function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return "";
  }
  if (Array.isArray(value)) {
    return value.map(formatValue).join(", ");
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

/** A price in cents as dollars, such as `1299` as "$12.99". */
export function formatCents(cents: number): string {
  return (cents / 100).toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
  });
}

/** A time in full, such as "Mar 14, 2026, 6:00 PM". */
export function formatTime(time: number): string {
  return new Date(time).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}
