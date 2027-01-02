
export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, startBucket){ this.one=bucketOne; this.two=bucketTwo; this.goal=goal; this.start=startBucket; }
  solve(){
    // BFS returning [moves, bucket] where bucket is 'one'/'two' indicating which bucket contains goal at end? Use python-like: return [steps, lastBucketName]
    const seen=new Set(); const q=[{x:0,y:0,last:this.start,moves:0}]; seen.add(`0,0,${this.start}`);
    while(q.length){
      const {x,y,last,moves}=q.shift();
      if(x===this.goal||y===this.goal) return [moves, last];
      const next=[];
      if(x!==this.one) next.push([this.one,y,'one']);
      if(y!==this.two) next.push([x,this.two,'two']);
      if(x!==0) next.push([0,y,'one']);
      if(y!==0) next.push([x,0,'two']);
      if(x>0&&y<this.two){ const a=Math.min(x,this.two-y); next.push([x-a,y+a,'two']); }
      if(y>0&&x<this.one){ const a=Math.min(y,this.one-x); next.push([x+a,y-a,'one']); }
      for(const [nx,ny,nl] of next){ const k=`${nx},${ny},${nl}`; if(!seen.has(k)){ seen.add(k); q.push({x:nx,y:ny,last:nl,moves:moves+1}); } }
    }
    return null;
  }
}
