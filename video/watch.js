const vid=document.querySelector('video'), play=document.querySelector('#video-play-btn'), cc=document.querySelector('.subtitles'), language=document.documentElement.lang;
const track=vid.addTextTrack('captions',language==='es'?'Español':'English',language);
const cues=JSON.parse(document.querySelector('#cues').textContent);
for(const [a,b,t] of cues) track.addCue(new VTTCue(a,b,t));
function status(){
 const enabled=track.mode==='showing';
 cc.setAttribute('aria-pressed',String(enabled));
 cc.textContent=(language==='es'?'Subtítulos':'Captions')+(enabled?' · ON':' · OFF');
}
function captions(on){track.mode=on?'showing':'hidden'; status()}
captions(document.querySelector('.litewatch')&&language==='en');
cc.onclick=()=>captions(track.mode!=='showing');
vid.textTracks.addEventListener('change',status);
function seek(time,mustPlay){
 if(Number.isFinite(time)&&time>=0&&time<39)vid.currentTime=time;
 if(mustPlay)vid.play().catch(()=>{play.hidden=false});
}
play.onclick=()=>seek(vid.ended?0:vid.currentTime,true);
vid.onplay=()=>{vid.classList.add('started');play.hidden=true};
vid.onended=()=>{vid.classList.remove('started');play.hidden=false};
const frames=[...document.querySelectorAll('.frame')];
function highlight(){
 const n=frames.filter(x=>+x.dataset.time<=vid.currentTime+.025).length-1;
 frames.forEach((x,i)=>x.setAttribute('aria-current',String(i===n)));
}
vid.ontimeupdate=highlight;
function fromUrl(){
 const sec=new URL(location.href).searchParams.get('t');
 if(sec!==null){seek(+sec,false);highlight()}
}
if(vid.readyState)fromUrl();else vid.addEventListener('loadedmetadata',fromUrl,{once:true});
document.querySelectorAll('[data-time]').forEach(x=>x.onclick=e=>{
 if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 e.preventDefault();
 seek(+x.dataset.time,true);
 document.querySelector('.stage').scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
});
let year=document.getElementById('year');if(year)year.textContent=new Date().getFullYear();
