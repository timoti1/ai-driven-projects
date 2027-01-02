
export const answer = (question) => {
  const q=question.toLowerCase().replace(/\?/g,'');
  const tokens=q.replace(/what is|plus|minus|multiplied by|times|divided by|square root of/g, m=>{
    return {plus:' + ', minus:' - ', 'multiplied by':' * ', times:' * ', 'divided by':' / ', 'square root of':' sqrt('}[m]||m;
  });
  // simpler token parse
  const expr=q.replace(/what is/g,'').replace(/plus/g,'+').replace(/minus/g,'-').replace(/multiplied by/g,'*').replace(/times/g,'*').replace(/divided by/g,'/');
  // handle sqrt: if contains 'square root of'
  let result=0;
  if(expr.includes('square root of')){
    const num=parseFloat(expr.split('square root of')[1]);
    return Math.sqrt(num);
  }
  return eval(expr.replace(/\s+/g,''));
};
