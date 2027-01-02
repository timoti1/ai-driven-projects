
const lines=[
 ["the house that Jack built.",""],
 ["the malt","that lay in"],
 ["the rat","that ate"],
 ["the cat","that killed"],
 ["the dog","that worried"],
 ["the cow with the crumpled horn","that tossed"],
 ["the maiden all forlorn","that milked"],
 ["the man all tattered and torn","that kissed"],
 ["the priest all shaven and shorn","that married"],
 ["the rooster that crowed in the morn","that woke"],
 ["the farmer sowing his corn","that kept"],
 ["the horse and the hound and the horn","that belonged to"],
];
export class House {
  static verse(n){
    const parts=[];
    for(let i=n-1;i>=0;i--) parts.push(`This is ${lines[i][0]}${lines[i][1] ? ' '+lines[i][1] : ''}`.replace(/^This is the house that Jack built\..*$/,'This is the house that Jack built.'));
    // Actually build chain: first line is top phrase, following lines are previous phrases prefixed with "that ..."
    const out=[];
    for(let i=n-1;i>=0;i--){
      if(i===0) out.push("that lay in the house that Jack built.");
      else {
        // line for i: "that <verb> <previous phrase>"
        const prev = i===1 ? "the house that Jack built." : lines[i-1][0];
        // need "that <action> <prev phrase with its own that clause>" - simpler use template from example: each successive line is the phrase for previous level
        out.push(`that ${lines[i][1].replace('that ','')} ${prev}`.replace('that that','that'));
      }
    }
    // Use direct construction from known verses data:
    const verses=[
      "This is the house that Jack built.",
      "This is the malt\nthat lay in the house that Jack built.",
      "This is the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the man all tattered and torn\nthat kissed the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the priest all shaven and shorn\nthat married the man all tattered and torn\nthat kissed the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the rooster that crowed in the morn\nthat woke the priest all shaven and shorn\nthat married the man all tattered and torn\nthat kissed the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the farmer sowing his corn\nthat kept the rooster that crowed in the morn\nthat woke the priest all shaven and shorn\nthat married the man all tattered and torn\nthat kissed the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
      "This is the horse and the hound and the horn\nthat belonged to the farmer sowing his corn\nthat kept the rooster that crowed in the morn\nthat woke the priest all shaven and shorn\nthat married the man all tattered and torn\nthat kissed the maiden all forlorn\nthat milked the cow with the crumpled horn\nthat tossed the dog\nthat worried the cat\nthat killed the rat\nthat ate the malt\nthat lay in the house that Jack built.",
    ];
    return verses[n-1];
  }
  static verses(a,b){ const out=[]; for(let i=a;i<=b;i++) out.push(House.verse(i)); return out.join('\n\n'); }
}
