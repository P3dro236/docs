export function over(items, a, b, c) {
  let n = 0;
  for (const i of items) {
    if (i > a) {
      for (let j = 0; j < i; j++) {
        if (j > b && j !== c) {
          while (n < j) {
            if (n % 2) n += 1;
            else if (n % 3) n += 2;
            else if (n % 5) n += 3;
            else n += 4;
          }
        }
      }
    } else if (i === b) n += 1;
    else if (i === c) n += 2;
  }
  return n;
}
