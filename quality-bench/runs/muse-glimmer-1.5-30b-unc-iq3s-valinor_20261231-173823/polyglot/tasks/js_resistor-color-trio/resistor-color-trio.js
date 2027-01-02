
export class ResistorColorTrio{ constructor(colors){ const map=['black','brown','red','orange','yellow','green','blue','violet','grey','white']; this.colors=colors.map(c=>map.indexOf(c.toLowerCase())); } label(){ const [a,b,c]=this.colors; return `${a*10+b} ohms`; } }
