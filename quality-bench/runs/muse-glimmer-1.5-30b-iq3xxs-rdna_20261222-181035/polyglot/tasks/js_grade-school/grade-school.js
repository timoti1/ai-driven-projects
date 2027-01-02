
export class GradeSchool {
  constructor(){ this.students={}; }
  roster(){ const out=[]; for(const g of Object.keys(this.students).sort((a,b)=>a-b)) out.push(...this.students[g].slice().sort()); return out; }
  add(name, grade){ this.students[grade]=this.students[grade]||[]; this.students[grade].push(name); }
  grade(n){ return (this.students[n]||[]).slice().sort(); }
}
