
export const say = (n) => {
  if(!Number.isInteger(n) || n<0 || n>999999999999) throw new Error('Number is invalid');
  if(n<20) return ['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen'][n];
  if(n<100) return ['','', 'twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety'][Math.floor(n/10)] + (n%10?'-'+['','one','two','three','four','five','six','seven','eight','nine'][n%10]:'');
  if(n<1000) return say(Math.floor(n/100))+' hundred'+(n%100?' '+say(n%100):'');
  const units=[['thousand',1e3],['million',1e6],['billion',1e9]];
  for(const [name,val] of units){ if(n>=val) return say(Math.floor(n/val))+' '+name+(n%val?' '+say(n%val):''); }
};
