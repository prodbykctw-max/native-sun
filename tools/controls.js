const S=n.S,K=n.K,out=[];const near=(x,y)=>Math.abs(x)<y;
const reset=()=>{for(const k in K)K[k]=0;Object.assign(n.T,{mx:0,my:0,beam:0,shield:0,boost:0});S.pos.set(0,150,0);S.facing=0;S.vel.set(0,0,0);S.yaw=0;S.pitch=0;S.charge=100;S.free=true};
const press=(c,t=1)=>{reset();dispatchEvent(new KeyboardEvent('keydown',{code:c}));go(t);const p=[S.pos.x,S.pos.y-150,S.pos.z].map(v=>+v.toFixed(1));dispatchEvent(new KeyboardEvent('keyup',{code:c}));go(.05);return p};
const T=(name,ok,v)=>out.push((ok?'PASS ':'FAIL ')+name+' '+JSON.stringify(v));let p;
p=press('KeyW');T('W forward',p[2]<-12&&near(p[0],1),p);p=press('KeyS');T('S back',p[2]>12,p);p=press('KeyA');T('A left',p[0]<-12,p);p=press('KeyD');T('D right',p[0]>12,p);p=press('Space');T('Space up',p[1]>12,p);p=press('KeyC');T('C down',p[1]<-12,p);p=press('ShiftLeft');T('Shift boost',p[2]<-40,p);
reset();go(1);T('no input stays put',S.pos.distanceTo({x:0,y:150,z:0})<.01,S.pos.toArray());
reset();n.T.mx=1;go(1);T('stick right',S.pos.x>12,S.pos.x);reset();n.T.my=-1;go(1);T('stick back',S.pos.z>12,S.pos.z);
reset();K.KeyF=1;go(1);T('beam spends light',S.charge<96,S.charge);reset();K.KeyE=1;go(1);T('shield up',S.shield>.9,S.shield);reset();S.charge=80;n.flare();T('flare spends 40',near(S.charge-40,.01),S.charge);
S.flareCd=0;S.charge=20;n.flare();T('flare refused when low',S.charge===20,S.charge);
reset();S.pos.set(0,3,40);S.vel.set(0,0,0);S.charge=50;const lit0=S.lit;go(2);T('shade or sun changes light',Math.abs(S.charge-50)>1,[S.lit,S.charge]);
// never inside a building: full speed into walls from many spots
let bad=0;for(let a=0;a<24;a++){reset();S.pos.set(0,20+a*2,(a-12)*20);S.yaw=a*.7;K.ShiftLeft=1;S.charge=100;for(let i=0;i<90;i++){n.step(1/30);S.charge=100;const h=n.inside(S.pos);if(h)bad++}}T('never inside a wall',bad===0,bad);
reset();K.KeyC=1;go(8);T('never under the street',S.pos.y>=.1,S.pos.y);
// down and up
n.begin();hideCard();S.pos.set(0,60,20);S.charge=3;n.hurt(7);T('knocked down',S.down>0&&S.lifts===1,S.down);go(4);T('people lift him',S.down===0&&S.charge>50,[S.down,S.charge]);
return out.join('\n');
