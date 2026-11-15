/**
 * Helper to display the value with the specified unit.
 * @param value 
 * @param unit 
 * @returns 
 */
export function formatSpec(
  value: number | null,
  unit: string,
): string {
  return value == null ? "N/A" : `${value} ${unit}`;
}

/**
 * Helper to display the ride specification. 
 * Capitalizes the first letter of the value.
 * @param value 
 * @param unit 
 * @returns 
 */
export function formatRideSpec(
  value: string | null
): string {
  return value == null ? "N/A" : value.charAt(0).toUpperCase() + value.slice(1);
}