(() => {
  const player=document.querySelector('#concepto .concept-img');
  const video=player?.querySelector('video');
  const button=player?.querySelector('[data-sound-toggle]');
  if(!video||!button)return;
  video.defaultMuted=false;
  const en=document.documentElement.lang==='en';
  let visible=false,manualOff=false,attempt=0,unlocked=false,priming=false;
  function sync(){
    const audible=!video.muted&&video.volume>0&&!video.paused;
    button.dataset.audible=String(audible);
    button.setAttribute('aria-pressed',String(audible));
    button.setAttribute('aria-label',audible?(en?'Mute video':'Silenciar vídeo'):(en?'Enable video sound':'Activar sonido del vídeo'));
    button.querySelector('span').textContent=audible?'SOUND OFF':'SOUND ON';
  }
  function mute(){attempt++;video.muted=true;sync();}
  async function enable(){
    if(!visible||manualOff||document.hidden||priming)return;
    const current=++attempt;
    video.muted=false;
    try{
      await video.play();
      unlocked=true;
      button.title="";
      if(current!==attempt)return;
      if(!visible||manualOff||document.hidden)video.muted=true;
    }catch{
      if(current===attempt){
        video.muted=true;video.play().catch(()=>{});
        button.title=en?"Your browser requires a tap to enable sound.":"Tu navegador necesita una pulsación para activar el sonido.";
      }
    }
    sync();
  }
  button.addEventListener('click',event=>{
    event.stopPropagation();
    if(!video.muted&&!video.paused){manualOff=true;mute();}
    else{manualOff=false;enable();}
  });
  new IntersectionObserver(entries=>{
    visible=entries[0].isIntersecting&&entries[0].intersectionRatio>=.2;
    if(visible)enable();else mute();
  },{threshold:[0,.2,.65]}).observe(video);
  player.addEventListener('pointerenter',enable);
  async function fromGesture(event){
    if(!event.isTrusted||button.contains(event.target)||manualOff)return;
    if(event.type==='keydown'&&['Tab','Escape','Shift','Control','Alt','Meta'].includes(event.key))return;
    if(visible){enable();return;}
    if(unlocked||priming||document.hidden)return;
    // Unlock this media element during an actual user gesture, without audible
    // playback outside the video. Preserve and restore its existing volume.
    priming=true;
    const volume=video.volume;
    video.volume=0;
    video.muted=false;
    try{await video.play();unlocked=true;}catch{/* The sound button remains available. */}
    finally{
      video.muted=true;
      video.volume=volume;
      priming=false;
      if(visible&&!manualOff&&!document.hidden)enable();else sync();
    }
  }
  document.addEventListener('click',fromGesture,{passive:true});
  document.addEventListener('touchend',fromGesture,{passive:true});
  document.addEventListener('keydown',fromGesture);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)mute();else if(visible)enable();});
  ['volumechange','play','pause'].forEach(event=>video.addEventListener(event,sync));
  sync();
})();
