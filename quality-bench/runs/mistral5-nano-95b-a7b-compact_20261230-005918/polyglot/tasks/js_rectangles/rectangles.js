export function count(diagram) {
  const lines = typeof diagram === 'string' ? diagram.replace(/\n$/, '').split('\n') : [...diagram];
  if (lines.length === 0) return 0;
  const width = lines[0].length;
  if (lines.some(line => line.length !== width)) throw new Error('Diagram must be rectangular');
  const horizontalBad = lines.map(line => {
    const bad = [0];
    for (let index = 0; index < width; index++) {
      bad[index + 1] = bad[index] + (!'-+'.includes(line[index]) ? 1 : 0);
    }
    return bad;
  });
  const verticalBad = Array.from({ length: width }, () => [0]);
  for (let column = 0; column < width; column++) {
    for (let row = 0; row < lines.length; row++) {
      verticalBad[column][row + 1] = verticalBad[column][row] +
        (!'|+'.includes(lines[row][column]) ? 1 : 0);
    }
  }
  const segmentIsClear = (prefix, start, end) => prefix[end] - prefix[start] === 0;
  let rectangles = 0;
  for (let top = 0; top < lines.length; top++) {
    for (let bottom = top + 1; bottom < lines.length; bottom++) {
      for (let left = 0; left < width; left++) {
        if (lines[top][left] !== '+' || lines[bottom][left] !== '+') continue;
        if (!segmentIsClear(verticalBad[left], top + 1, bottom)) continue;
        for (let right = left + 1; right < width; right++) {
          if (lines[top][right] !== '+' || lines[bottom][right] !== '+') continue;
          if (!segmentIsClear(verticalBad[right], top + 1, bottom)) continue;
          if (!segmentIsClear(horizontalBad[top], left + 1, right)) continue;
          if (!segmentIsClear(horizontalBad[bottom], left + 1, right)) continue;
          rectangles++;
        }
      }
    }
  }
  return rectangles;
}
