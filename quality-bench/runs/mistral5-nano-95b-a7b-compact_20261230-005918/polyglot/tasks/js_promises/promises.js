const asPromise = value => value && typeof value.then === 'function'
  ? value
  : new Promise(resolve => resolve(value));

export const promisify = (function_) => (...args) => new Promise((resolve, reject) => {
  function_(...args, (error, data) => error ? reject(error) : resolve(data));
});

export const all = (promises) => new Promise((resolve, reject) => {
  const values = new Array(promises.length);
  let remaining = promises.length;
  if (!remaining) return resolve([]);
  promises.forEach((promise, index) => asPromise(promise).then(value => {
    values[index] = value;
    if (--remaining === 0) resolve(values);
  }, reject));
});

export const allSettled = (promises) => new Promise((resolve, reject) => {
  const values = new Array(promises.length);
  let remaining = promises.length;
  if (!remaining) return resolve([]);
  promises.forEach((promise, index) => asPromise(promise).then(value => {
    values[index] = { status: 'fulfilled', value };
    if (--remaining === 0) resolve(values);
  }, reason => {
    values[index] = { status: 'rejected', reason };
    if (--remaining === 0) resolve(values);
  }));
});

export const race = (promises) => new Promise((resolve, reject) => {
  promises.forEach(promise => asPromise(promise).then(resolve, reject));
});

export const any = (promises) => new Promise((resolve, reject) => {
  if (!promises.length) return reject(new Error('All promises were rejected'));
  let remaining = promises.length;
  const reasons = new Array(promises.length);
  promises.forEach((promise, index) => asPromise(promise).then(resolve, reason => {
    reasons[index] = reason;
    if (--remaining === 0) reject(new AggregateError(reasons, 'All promises were rejected'));
  }));
});
