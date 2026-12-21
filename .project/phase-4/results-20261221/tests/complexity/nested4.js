export function nested4(items, a, b) {
  for (const i of items) {
    if (i > a) {
      for (let j = 0; j < i; j++) {
        if (j > b) return j;
      }
    }
  }
  return null;
}
