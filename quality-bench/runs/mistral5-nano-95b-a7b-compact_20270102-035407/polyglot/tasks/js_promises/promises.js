export const promisify = fn => (...args) => new Promise((resolve, reject) => {
  fn(...args, (error, data) => error ? reject(error) : resolve(data));
});

export const all = promises => new Promise((resolve, reject) => {
  const values = new Array(promises.length);
  let remaining = promises.length;
  if (!remaining) { resolve([]); return; }
  promises.forEach((promise, index) => Promise.resolve(promise).then(value => {
    values[index] = value;
    if (--remaining === 0) resolve(values);
  }, reject));
});

export const allSettled = promises => new Promise(resolve => {
  const values = new Array(promises.length);
  let remaining = promises.length;
  if (!remaining) { resolve([]); return; }
  promises.forEach((promise, index) => Promise.resolve(promise).then(value => {
    values[index] = { status: 'fulfilled', value };
    if (--remaining === 0) resolve(values);
  }, reason => {
    values[index] = { status: 'rejected', reason };
    if (--remaining === 0) resolve(values);
  }));
});

export const race = promises => new Promise((resolve, reject) => {
  promises.forEach(promise => Promise.resolve(promise).then(resolve, reject));
});

export const any = promises => new Promise((resolve, reject) => {
  const errors = new Array(promises.length);
  let remaining = promises.length;
  if (!remaining) { reject(new AggregateError([])); return; }
  promises.forEach((promise, index) => Promise.resolve(promise).then(resolve, reason => {
    errors[index] = reason;
    if (--remaining === 0) reject(new AggregateError(errors));
  }));
});
