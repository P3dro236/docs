const handlers = { a: (v) => v.trim(), b: (v) => v.toUpperCase(), c: (v) => v.toLowerCase() };
export const flat = (kind, value) => handlers[kind](value);
