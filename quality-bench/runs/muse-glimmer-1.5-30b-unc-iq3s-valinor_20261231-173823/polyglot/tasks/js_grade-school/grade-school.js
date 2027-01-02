
export class GradeSchool{ constructor(){this.students={};} roster(){ return Object.values(this.students).flat().sort(); } add(name,grade){ (this.students[grade]??=[]).push(name); } grade(g){ return [...(this.students[g]||[])].sort(); } }
