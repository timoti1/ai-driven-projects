
const SHARPS=['A','A#','B','C','C#','D','D#','E','F','F#','G','G#'];
const FLATS=['A','Bb','B','C','Db','D','Eb','E','F','Gb','G','Ab'];
export class Scale {
  constructor(tonic){ this.tonic=tonic; this.useFlats=/^[FB]/.test(tonic) || tonic.endsWith('b') || ['F','Bb','Eb','Ab','Db','Gb'].includes(tonic); }
  chromatic(){
    const base=this.useFlats?FLATS:SHARPS;
    const pitch=n=>{ const m={'A':0,'B':2,'C':3,'D':5,'E':7,'F':8,'G':10}; let o=m[n[0]]; if(n.endsWith('#')) o++; if(n.endsWith('b')) o--; return o%12; };
    const idx=base.findIndex(n=>pitch(n)===pitch(this.tonic));
    return base.slice(idx).concat(base.slice(0,idx));
  }
  interval(intervals){
    const chrom=this.chromatic(); let pos=0; const out=[chrom[0]];
    for(const iv of intervals){ pos+= iv==='M'?2: iv==='m'?1:3; out.push(chrom[pos%12]); }
    return out;
  }
}
