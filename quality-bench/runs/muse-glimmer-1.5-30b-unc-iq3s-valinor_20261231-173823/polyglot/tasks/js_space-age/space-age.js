
export const age=(planet,seconds)=>{ const factors={Mercury:0.24,Earth:1,Neptune:164.8,Mars:1.88,Venus:0.615,Jupiter:11.86,Saturn:29.45,Uranus:84.01,Pluto:248.71}; if(!(planet in factors)) throw new Error('invalid planet'); const years=seconds/31557600; return +(years/factors[planet]).toFixed(2); };
