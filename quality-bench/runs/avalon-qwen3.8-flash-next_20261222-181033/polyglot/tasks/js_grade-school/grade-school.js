export class GradeSchool {
  constructor() {
    this.db = {};
  }

  roster() {
    const copy = {};
    const grades = Object.keys(this.db).sort((a, b) => Number(a) - Number(b));
    for (const grade of grades) {
      copy[grade] = this.db[grade].slice().sort();
    }
    return copy;
  }

  add(name, grade) {
    const all = [];
    for (const gradeKey of Object.keys(this.db)) {
      all.push(...this.db[gradeKey]);
    }
    if (all.includes(name)) return;
    if (!this.db[grade]) this.db[grade] = [];
    if (!this.db[grade].includes(name)) this.db[grade].push(name);
  }

  grade(gradeNumber) {
    const students = this.db[gradeNumber];
    if (!students) return [];
    return students.slice().sort();
  }
}
