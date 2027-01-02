export const promisify = (fn) => {
  return (...args) =>
    new Promise((resolve, reject) => {
      fn(...args, (error, value) => {
        if (error) reject(error);
        else resolve(value);
      });
    });
};

export const all = (promises) => {
  return new Promise((resolve, reject) => {
    const list = Array.from(promises);
    const results = new Array(list.length);
    let remaining = list.length;
    if (remaining === 0) {
      resolve(results);
      return;
    }
    list.forEach((promise, index) => {
      Promise.resolve(promise).then(
        (value) => {
          results[index] = value;
          remaining -= 1;
          if (remaining === 0) resolve(results);
        },
        (error) => reject(error),
      );
    });
  });
};

export const allSettled = (promises) => {
  return new Promise((resolve) => {
    const list = Array.from(promises);
    const results = new Array(list.length);
    let remaining = list.length;
    if (remaining === 0) {
      resolve(results);
      return;
    }
    list.forEach((promise, index) => {
      Promise.resolve(promise).then(
        (value) => {
          results[index] = { status: 'fulfilled', value };
          remaining -= 1;
          if (remaining === 0) resolve(results);
        },
        (reason) => {
          results[index] = { status: 'rejected', reason };
          remaining -= 1;
          if (remaining === 0) resolve(results);
        },
      );
    });
  });
};

export const race = (promises) => {
  return new Promise((resolve, reject) => {
    for (const promise of Array.from(promises)) {
      Promise.resolve(promise).then(resolve, reject);
    }
  });
};

export const any = (promises) => {
  return new Promise((resolve, reject) => {
    const list = Array.from(promises);
    let remaining = list.length;
    if (remaining === 0) return;
    list.forEach((promise) => {
      Promise.resolve(promise).then(
        (value) => resolve(value),
        () => {
          remaining -= 1;
          if (remaining === 0) reject(new Error('No Promise in Promise.any was resolved'));
        },
      );
    });
  });
};
