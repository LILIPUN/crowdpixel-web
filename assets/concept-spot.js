(() => {
  const player=document.querySelector('#concepto .concept-img');
  const video=player?.querySelector('video');
  const button=player?.querySelector('[data-sound-toggle]');
  if(!video||!button)return;
  video.defaultMuted=false;
  const en=document.documentElement.lang==='en';
  let visible=false,manualOff=false,attempt=0;
  function sync(){
    const audible=!video.muted&&video.volume>0&&!video.paused;
    button.dataset.audible=String(audible);
    button.setAttribute('aria-pressed',String(audible));
    button.setAttribute('aria-label',audible?(en?'Mute video':'Silenciar vídeo'):(en?'Enable video sound':'Activar sonido del vídeo'));
    button.querySelector('span').textContent=audible?'SOUND OFF':'SOUND ON';
  }
  function mute(){attempt++;video.muted=true;sync();}
  async function enable(){
    if(!visible||manualOff||document.hidden)return;
    const current=++attempt;
    video.muted=false;
    try{
      await video.play();
      if(current!==attempt)return;
      if(!visible||manualOff||document.hidden)video.muted=true;
    }catch{
      if(current===attempt){video.muted=true;video.play().catch(()=>{});}
    }
    sync();
  }
  button.addEventListener('click',event=>{
    event.stopPropagation();
    if(!video.muted&&!video.paused){manualOff=true;mute();}
    else{manualOff=false;enable();}
  });
  new IntersectionObserver(entries=>{
    visible=entries[0].isIntersecting&&entries[0].intersectionRatio>=.35;
    if(visible)enable();else mute();
  },{threshold:[0,.35,.65]}).observe(video);
  player.addEventListener('pointerenter',enable);
  document.addEventListener('pointerdown',event=>{
    if(!button.contains(event.target)&&visible&&!manualOff)enable();
  },{passive:true});
  document.addEventListener('keydown',event=>{
    if(event.key!=='Tab'&&visible&&!manualOff&&!button.contains(event.target))enable();
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)mute();else if(visible)enable();});
  ['volumechange','play','pause'].forEach(event=>video.addEventListener(event,sync));
  sync();
})();
