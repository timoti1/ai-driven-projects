
export class Triangle{ constructor(...sides){ this.sides=sides; } get isEquilateral(){ return this.sides.length===3&&this.sides.every(s=>s===this.sides[0])&&this.sides[0]>0; } get isIsosceles(){ const [a,b,c]=this.sides; return (a+b>c&&a+c>b&&b+c>a)&&(a===b||a===c||b===c); } get isScalene(){ const [a,b,c]=this.sides; return a+b>c&&a+c>b&&b+c>a&&a!==b&&b!==c&&a!==c; } }
