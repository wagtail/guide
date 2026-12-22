/**
 * Delay calling `callback` until `wait` milliseconds have passed without it
 * being called again. Trailing-edge only, which is all we need for search.
 */
export function debounce<Args extends unknown[]>(
  callback: (...args: Args) => void,
  wait: number,
) {
  let timeout: number | undefined;

  return (...args: Args) => {
    window.clearTimeout(timeout);
    timeout = window.setTimeout(() => callback(...args), wait);
  };
}
