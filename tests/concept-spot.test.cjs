const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(require('node:path').join(__dirname,'../assets/concept-spot.js'),'utf8');
function fixture(){
  const listeners=()=>({handlers:{},addEventListener(k,f){(this.handlers[k]??=[]).push(f);},emit(k,event={}){for(const f of this.handlers[k]??[])f(event);}});
  let gesture=false,permitted=false,observe;
  const video=Object.assign(listeners(),{muted:true,volume:.7,paused:false,play(){if(gesture&&!this.muted)permitted=true;if(!this.muted&&!permitted)return Promise.reject(Error('NotAllowedError'));this.paused=false;return Promise.resolve();}});
  const label={textContent:''};
  const button=Object.assign(listeners(),{dataset:{},title:'',setAttribute(){},contains(t){return t===this;},querySelector(){return label;}});
  const player=Object.assign(listeners(),{querySelector(s){return s==='video'?video:button;}});
  const document=Object.assign(listeners(),{hidden:false,documentElement:{lang:'es'},querySelector(){return player;}});
  const context={document,IntersectionObserver:class{constructor(f){observe=f;}observe(){}}};
  vm.runInNewContext(source,context);
  return {video,button,label,enter:()=>observe([{isIntersecting:true,intersectionRatio:.5}]),leave:()=>observe([{isIntersecting:false,intersectionRatio:0}]),gesture(kind='click',target={}){gesture=true;document.emit(kind,{isTrusted:true,target,key:'Enter'});gesture=false;},mute(){button.emit('click',{stopPropagation(){}});}};
}
const settle=()=>new Promise(resolve=>setImmediate(resolve));
test('blocked autoplay remains muted and explains the required interaction',async()=>{const f=fixture();f.enter();await settle();assert.equal(f.video.muted,true);assert.match(f.button.title,/pulsación/);});
test('a click before reaching the video enables later audible playback',async()=>{const f=fixture();f.leave();f.gesture();await settle();assert.equal(f.video.muted,true);assert.equal(f.video.volume,.7);f.enter();await settle();assert.equal(f.video.muted,false);assert.equal(f.label.textContent,'SOUND OFF');});
test('a touch gesture also unlocks the element without outside audio',async()=>{const f=fixture();f.leave();f.gesture('touchend');await settle();assert.equal(f.video.muted,true);f.enter();await settle();assert.equal(f.video.muted,false);f.leave();assert.equal(f.video.muted,true);});
test('manual silence survives scrolling and subsequent page clicks',async()=>{const f=fixture();f.gesture();await settle();f.enter();await settle();f.mute();f.leave();f.enter();f.gesture();await settle();assert.equal(f.video.muted,true);assert.equal(f.label.textContent,'SOUND ON');});
