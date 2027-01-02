export class GradeSchool {
  constructor() {
    this._students = {}; // grade -> Set of names
    this._grades = {};   // name -> grade
  }

  add(name, grade) {
    if (name in this._grades) {
      throw new Error("student already in roster");
    }
    if (!this._students[grade]) this._students[grade] = new Set();
    this._students[grade].add(name);
    this._grades[name] = grade;
  }

  roster() {
    const out = [];
    const grades = Object.keys(this._students).map(Number).sort((a, b) => a - b);
    for (const grade of grades) {
      out.push(...[...this._students[grade]].sort());
    }
    return out;
  }

  grade(grade) {
    return this._students[grade] ? [...this._students[grade]].sort() : [];
  }
}