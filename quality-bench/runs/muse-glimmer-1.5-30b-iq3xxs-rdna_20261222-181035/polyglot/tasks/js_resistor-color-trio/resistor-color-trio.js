
const colors=['black','brown','red','orange','yellow','green','blue','violet','grey','white'];
export class ResistorColorTrio {
  constructor(color1, color2, color3){ this.c1=color1; this.c2=color2; this.c3=color3; }
  label(){
    const d1=colors.indexOf(this.c1), d2=colors.indexOf(this.c2), exp=colors.indexOf(this.c3);
    const val=(d1*10+d2)*10**exp;
    return val>=1000? `${val/1000}k ohms` : `${val} ohms`;
  }
}
