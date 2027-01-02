export const promisify = (fn) => {
  return (...args) =>
    new Promise((resolve, reject) => {
      fn(...args, (...cbArgs) => {
        if (cbArgs.length === 0) {
          resolve(undefined);
        } else if (cbArgs.length === 1) {
          if (cbArgs[0] instanceof Error) reject(cbArgs[0]);
          else resolve(cbArgs[0]);
        } else {
          if (cbArgs[0]) reject(cbArgs[0]);
          else resolve(cbArgs[1]);
        }
      });
    });
};

export const all = (promises) =>
  new Promise((resolve, reject) => {
    const arr = [...promises];
    const out = [];
    let remaining = arr.length;
    if (remaining === 0) return resolve(out);
    arr.forEach((p, i) =>
      Promise.resolve(p).then(
        (v) => {
          out[i] = v;
          if (--remaining === 0) resolve(out);
        },
        reject
      )
    );
  });

export const allSettled = (promises) =>
  new Promise((resolve) => {
    const arr = [...promises];
    const out = [];
    let remaining = arr.length;
    if (remaining === 0) return resolve(out);
    arr.forEach((p, i) =>
      Promise.resolve(p).then(
        (v) => {
          out[i] = { status: "fulfilled", value: v };
          if (--remaining === 0) resolve(out);
        },
        (e) => {
          out[i] = { status: "rejected", reason: e };
          if (--remaining === 0) resolve(out);
        }
      )
    );
  });

export const race = (promises) =>
  new Promise((resolve, reject) => {
    [...promises].forEach((p) => Promise.resolve(p).then(resolve, reject));
  });

export const any = (promises) =>
  new Promise((resolve, reject) => {
    const arr = [...promises];
    const errors = [];
    let remaining = arr.length;
    if (remaining === 0) {
      return reject(new AggregateError([], "All promises were rejected"));
    }
    arr.forEach((p) =>
      Promise.resolve(p).then(
        resolve,
        (e) => {
          errors.push(e);
          if (--remaining === 0) {
            reject(new AggregateError(errors, "All promises were rejected"));
          }
        }
      )
    );
  });