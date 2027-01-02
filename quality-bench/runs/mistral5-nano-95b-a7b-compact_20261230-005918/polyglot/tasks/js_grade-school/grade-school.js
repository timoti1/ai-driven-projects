export class GradeSchool {
  constructor() {
    this.students = [];
  }

  roster() {
    return this.students
      .map(student => ({ ...student }))
      .sort((a, b) => a.grade - b.grade || a.name.localeCompare(b.name));
  }

  add(name, grade) {
    if (this.students.some(student => student.name === name)) {
      throw new Error(`${name} has already been added`);
    }
    this.students.push({ name, grade });
  }

  grade(gradeNumber) {
    return this.students
      .filter(student => student.grade === gradeNumber)
      .map(student => student.name)
      .sort();
  }
}
