
const animals=[
 ["fly",""],
 ["spider","It wriggled and jiggled and tickled inside her."],
 ["bird","How absurd to swallow a bird!"],
 ["cat","Imagine that, to swallow a cat!"],
 ["dog","What a hog, to swallow a dog!"],
 ["goat","Just opened her throat and swallowed a goat!"],
 ["cow","I don't know how she swallowed a cow!"],
 ["horse","She only swallowed the horse!\nShe'd never do it again!"],
];
export class Song {
  verse(n){
    const idx=n-1; const [name,extra]=animals[idx];
    const lines=[`I know an old lady who swallowed a ${name}.`];
    if(extra) lines.push(...extra.split('\n'));
    if(idx===animals.length-1){ /* already included */ }
    else {
      for(let j=idx; j>0; j--){
        const prev=animals[j-1][0];
        const suffix=(j-1===1)?' that wriggled and jiggled and tickled inside her':'';
        lines.push(`She swallowed the ${animals[j][0]} to catch the ${prev}${suffix}.`);
      }
      lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
    }
    return lines.join('\n');
  }
  verses(start, end){
    const out=[]; for(let i=start;i<=end;i++) out.push(this.verse(i)); return out.join('\n\n');
  }
}
