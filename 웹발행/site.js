{
 const chat = "__CHAT__";
 const $ = s => document.querySelector(s), en = document.documentElement.lang === 'en', say = $('#say');
 let timer;
 document.querySelectorAll('[data-talk]').forEach(b => b.addEventListener('click', () => {
  if (chat) { open(chat, '_blank', 'noopener'); return; }
  say.textContent = en ? 'Chat is not open yet.' : '상담 창을 준비하고 있습니다.';
  say.hidden = false; clearTimeout(timer); timer = setTimeout(() => say.hidden = true, 3500);
 }));
 // 큰 제목을 한 줄씩 차례로 보여 줍니다.
 const lead = $('.lead');
 if (lead) lead.innerHTML = lead.innerHTML.split(/<br\/?>/).map((line, i) => `<span class="line" style="--i:${i}">${line}</span>`).join(' ');
 // 함께한 일의 탭
 const tabs = [...document.querySelectorAll('.tabs a')];
 const pick = () => {
  const now = tabs.some(a => a.hash === location.hash) ? location.hash : '#websites';
  document.querySelectorAll('[data-tab]').forEach(el => { el.hidden = el.dataset.tab !== now; });
  tabs.forEach(a => a.hash === now ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
 };
 if (tabs.length) { addEventListener('hashchange', pick); pick(); }
 const toTop = $('#to-top');
 const checkEnd = () => toTop.classList.toggle('on', scrollY > 200 && innerHeight + scrollY > document.documentElement.scrollHeight - 240);
 ['scroll', 'resize'].forEach(type => addEventListener(type, checkEnd, { passive: true }));
 toTop.addEventListener('click', () => { scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' }); $('header a').focus({ preventScroll: true }); });
}
