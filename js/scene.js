(function(){
  var CFG={layers:[
    // ---- punyamu (sesuaikan nama berkas) ----
    {src:'assets/langit.webp',full:true,d:.10},
    {src:'assets/awan.png',full:true,d:.25},
    {src:'assets/gunung-agung.png',d:.30,L:[50,30,80],P:[50,34,150]},
    // ---- hasil ukiran.py ----
    {src:'assets/layers/tedung-kiri.png', d:.55,L:[43.8,39,5.8],P:[29,45,19.7]},
    {src:'assets/layers/tedung-kanan.png',d:.55,L:[56.7,39,5.8],P:[71,45,19.7]},
    {src:'assets/layers/kulkul.png',      d:.60,L:[30,37,12.3],P:[17,43,40],sway:{strips:1,amp:.6,dur:7}},
    {src:'assets/layers/kori.png',        d:.80,L:[50,20,11.2],P:[50,24,38]},
    {src:'assets/layers/arca-kiri.png',   d:.90,L:[45.3,31,3],P:[34,36,10.2]},
    {src:'assets/layers/arca-kanan.png',  d:.90,L:[54.7,31,3],P:[66,36,10.2]},
    {src:'assets/layers/tiang-kiri.png',  d:1.0,L:[41.3,22,6],P:[20.4,26.5,20.4],sway:{strips:1,amp:1,dur:5}},
    {src:'assets/layers/tiang-kanan.png', d:1.0,L:[58.7,22,6],P:[79.6,26.5,20.4],sway:{strips:1,amp:1,dur:5.6}},
    {src:'assets/layers/lengkung-kiri.png', d:1.1,L:[43.1,16.6,6.2],P:[26.4,20.3,21]},
    {src:'assets/layers/lengkung-kanan.png',d:1.1,L:[56.9,16.6,6.2],P:[73.6,20.3,21]},
    // ---- punyamu: hewan, pohon (5 lajur bergoyang), bunga ----
    {src:'assets/jalak.png',d:1.3,L:[36,6,8],P:[28,10,24]},
    {src:'assets/pohon-kiri.png',d:1.7,L:[9,0,26],P:[16,8,58],sway:{strips:5,amp:2.2,dur:6}},
    {src:'assets/pohon-kanan.png',d:1.7,L:[91,0,26],P:[84,8,58],sway:{strips:5,amp:2.2,dur:6.8}},
    {src:'assets/bunga-kiri.png',d:2.0,L:[6,0,14],P:[14,0,34],sway:{strips:1,amp:1.4,dur:4.5}},
    {src:'assets/bunga-kanan.png',d:2.0,L:[94,0,14],P:[86,0,34],sway:{strips:1,amp:1.4,dur:5}}
  ]};

  var cover=document.getElementById('cover'),stage=document.getElementById('stage');
  var mq=matchMedia('(orientation:portrait)'),items=[];

  function place(it){var p=mq.matches?it.l.P:it.l.L;if(!p)return;
    it.box.style.left=p[0]+'%';it.box.style.bottom=p[1]+'%';it.box.style.width='calc(var(--u) * '+p[2]+')'}

  CFG.layers.forEach(function(l){
    var ly=document.createElement('div');ly.className='ly'+(l.full?' full':'');
    var img=new Image();img.decoding='async';img.draggable=false;img.alt='';
    img.onerror=function(){ly.remove()};
    img.onload=function(){
      var box=document.createElement('div');box.className='obj';
      if(l.full){ly.appendChild(img)}
      else{
        box.style.aspectRatio=img.naturalWidth+'/'+img.naturalHeight;
        var s=l.sway;
        if(s){
          var n=s.strips||1;box.classList.add('strips');
          box.style.setProperty('--amp',s.amp||2);box.style.setProperty('--dur',(s.dur||6)+'s');
          for(var i=0;i<n;i++){
            var c=img.cloneNode();
            if(n>1){var ov=.8,a=Math.max(0,i/n*100-ov),b=Math.max(0,100-(i+1)/n*100-ov);
              c.style.clipPath='inset(0 '+b+'% 0 '+a+'%)';}
            c.style.transformOrigin=((i+.5)/n*100)+'% 100%';
            c.style.setProperty('--dl',(-i*.9)+'s');
            box.appendChild(c);
          }
        }else box.appendChild(img);
        ly.appendChild(box);
        var it={l:l,box:box};place(it);items.push(it);
      }
    };
    img.src=l.src;stage.appendChild(ly);
    items.push({ly:ly,d:l.d||0});
  });
  mq.addEventListener('change',function(){items.forEach(function(it){if(it.l)place(it)})});

  // paralaks: kursor / miring HP / melayang sendiri + gulir
  var tx=0,ty=0,cx=0,cy=0,act=false,sy=0,on=true;
  addEventListener('pointermove',function(e){tx=(e.clientX/innerWidth-.5)*2;ty=(e.clientY/innerHeight-.5)*2;act=true});
  addEventListener('pointerdown',function(){
    if(window.DeviceOrientationEvent&&typeof DeviceOrientationEvent.requestPermission==='function')
      DeviceOrientationEvent.requestPermission().catch(function(){});
  },{once:true});
  addEventListener('deviceorientation',function(e){if(e.gamma==null)return;
    tx=Math.max(-1,Math.min(1,e.gamma/22));ty=Math.max(-1,Math.min(1,(e.beta-50)/26));act=true});
  addEventListener('scroll',function(){sy=scrollY},{passive:true});
  new IntersectionObserver(function(e){on=e[0].isIntersecting}).observe(cover);
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;

  function loop(t){
    if(on){
      var s=t/1000,ax=act?0:Math.sin(s*.5)*.45,ay=act?0:Math.cos(s*.4)*.2;
      cx+=(tx+ax-cx)*.07;cy+=(ty+ay-cy)*.07;
      items.forEach(function(it){if(!it.ly)return;
        it.ly.style.transform='translate3d('+(-cx*it.d*14).toFixed(2)+'px,'+(-cy*it.d*8-sy*it.d*.1).toFixed(2)+'px,0)'});
    }
    requestAnimationFrame(loop);
  }
  if(!reduce)requestAnimationFrame(loop);

  // nama tamu: ?tamu=Nadine, ?to=Nadine, atau /nadine
  var q=new URLSearchParams(location.search),n=q.get('tamu')||q.get('to');
  if(!n){var p=decodeURIComponent(location.pathname).split('/').filter(Boolean),last=p[p.length-1];
    if(last&&!/\.\w+$/.test(last))n=last}
  if(n)document.getElementById('tamu').textContent=
    n.replace(/[-_+]/g,' ').replace(/(^|\s)\p{L}/gu,function(c){return c.toUpperCase()});
})();
