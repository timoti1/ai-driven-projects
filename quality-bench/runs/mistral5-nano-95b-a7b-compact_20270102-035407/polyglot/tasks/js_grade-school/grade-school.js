export class GradeSchool {
  constructor() { this.grades = new Map(); this.students = new Set(); }
  roster() {
    const result = [];
    for (const grade of [...this.grades.keys()].sort((a,b) => a-b)) {
      for (const name of this.grades.get(grade).slice().sort()) result.push(name);
    }
    return result;
  }
  add(name, grade) {
    if (this.students.has(name)) throw new Error(`${name} is already enrolled`);
    this.students.add(name);
    if (!this.grades.has(grade)) this.grades.set(grade, []);
    this.grades.get(grade).push(name);
  }
  grade(gradeNumber) { return (this.grades.get(gradeNumber) || []).slice().sort(); }
}
