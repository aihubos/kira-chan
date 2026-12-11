/* KIRA shared viewer: theme toggle, keyboard navigation (daily editions wrap economy <-> AI; other readers wrap within the deck), button tooltips. */
(function(){
var root=document.documentElement,KEY='kira-theme';
function apply(t){root.dataset.theme=t;var b=document.querySelector('.kira-theme-toggle');if(b){var n=t==='dark'?'라이트':'다크';b.textContent=(t==='dark'?'☀️ ':'🌙 ')+n;b.title=n+' 모드로 바꾸기';b.setAttribute('aria-label',n+' 모드로 바꾸기');b.setAttribute('aria-pressed',String(t==='dark'))}}
var mq=matchMedia('(prefers-color-scheme: dark)'),stored=null;try{stored=localStorage.getItem(KEY)}catch(e){}
var isHome=!!document.querySelector('.shell .brand');if(isHome)document.body.classList.add('home');
var tb=document.createElement('button');tb.type='button';tb.className='kira-theme-toggle';
tb.onclick=function(){var t=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem(KEY,t)}catch(e){}apply(t)};
var hb=document.querySelector('.shell header #refresh');if(isHome&&hb)hb.before(tb);else document.body.append(tb);
apply(stored||(mq.matches?'dark':'light'));
if(mq.addEventListener)mq.addEventListener('change',function(e){var s=null;try{s=localStorage.getItem(KEY)}catch(x){}if(!s)apply(e.matches?'dark':'light')});
var eco=/\/\d{4}-\d{2}-\d{2}\/economy\/(index\.html)?$/.test(location.pathname);
var dailyAI=/\/\d{4}-\d{2}-\d{2}\/(index\.html)?$/.test(location.pathname);
var isDailyPair=eco||dailyAI;
function hint(t){var s=document.createElement('span');s.className='kira-keyhint';s.textContent=t;return s}
function nav(url){fetch(url,{method:'HEAD'}).then(function(r){if(r.ok)location.href=url}).catch(function(){location.href=url})}
var hasReader=typeof go==='function'&&document.querySelector('#next');
// labels
[['#prev','이전 카드 (← / ↑ / Shift+스페이스)'],['#next','다음 카드 (→ / ↓ / 스페이스)'],['#refresh','발행 상태 새로고침'],['#bookmark','이 페이지를 즐겨찾기에 추가'],['#all','이미지 10장을 PNG로 모두 받기'],['#copy','Threads 게시문을 클립보드에 복사'],['#textdown','게시문을 텍스트 파일로 저장'],['#linkCopy','이 페이지 주소 복사'],['#telegram','텔레그램으로 이 페이지 공유'],['.kakao-float','카카오톡 나에게 보내기']].forEach(function(p){document.querySelectorAll(p[0]).forEach(function(el){if(!el.title)el.title=p[1];if(!el.getAttribute('aria-label')&&p[0].charAt(0)==='#'&&!el.textContent.trim().length)el.setAttribute('aria-label',p[1])})});
document.querySelectorAll('button,a.button').forEach(function(el){if(!el.title){var l=el.getAttribute('aria-label')||el.textContent.trim();if(l)el.title=l}});
if(hasReader){var bar=document.querySelector('.readerbar');if(bar){var old=bar.querySelector('.readerhint');if(old)old.remove();bar.append(hint(isDailyPair?('← → / 스페이스로 넘기기 · 끝에서 '+(eco?'AI판':'경제판')+'으로'):'← → / 스페이스로 넘기기 · 끝에서 처음으로'))}
 var other=eco?'../':'economy/';
 var setTo=function(i){var tr=document.querySelector('.track');var t=tr&&tr.style.transition;if(tr)tr.style.transition='none';current=0;lockedUntil=0;for(var k=0;k<i;k++){lockedUntil=0;go(1)}lockedUntil=0;if(tr){tr.offsetHeight;tr.style.transition=t}};
 var m=location.hash.match(/card=(last|\d+)/);if(m){var n=document.querySelectorAll('.track .slide').length;setTo(m[1]==='last'?n-1:Math.max(0,Math.min(n-1,(+m[1])-1)));history.replaceState(null,'',location.pathname+location.search)}
 window.kiraStep=function(d){var n=document.querySelectorAll('.track .slide').length;if(isDailyPair){if(d>0&&current>=n-1)return nav(other+'#card=1');if(d<0&&current<=0)return nav(other+'#card=last');return go(d)}if(d>0&&current>=n-1)return setTo(0);if(d<0&&current<=0)return setTo(n-1);go(d)};
 document.querySelectorAll('#prev,#next').forEach(function(b){b.disabled=false});
 var pb=document.querySelector('#prev'),nb=document.querySelector('#next');
 pb.onclick=function(){kiraStep(-1)};nb.onclick=function(){kiraStep(1)};
 new MutationObserver(function(){if(pb.disabled)pb.disabled=false;if(nb.disabled)nb.disabled=false}).observe(document.querySelector('.readerbar'),{subtree:true,attributes:true,attributeFilter:['disabled']});
}else if(isHome){var f=document.querySelector('footer');if(f)f.append(hint('→ / 스페이스: 경제판 · ←: AI판'))}
document.addEventListener('keydown',function(e){
 if(e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey)return;
 var a=document.activeElement,tag=a&&a.tagName;
 if(a&&(a.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(tag)))return;
 if(document.querySelector('dialog[open],#extras[open]'))return;
 var k=e.key,d=0;
 if(k==='ArrowRight'||k==='ArrowDown'||k==='PageDown')d=e.shiftKey?0:1;else if(k==='ArrowLeft'||k==='ArrowUp'||k==='PageUp')d=e.shiftKey?0:-1;else if(k===' '||k==='Spacebar'){if((tag==='BUTTON'||tag==='A'||tag==='SUMMARY')&&a!==document.querySelector('#next')&&a!==document.querySelector('#prev'))return;d=e.shiftKey?-1:1}
 if(!d)return;e.preventDefault();e.stopPropagation();
 if(hasReader)return kiraStep(d);
 if(isHome){var s=d>0?'#economy a.open':'#ai a.open',l=document.querySelector(s);if(l&&!l.hidden&&l.getAttribute('href'))location.href=l.getAttribute('href').replace(/#.*$/,'')+(d>0?'#card=1':'#card=last')}
},true);
})();
