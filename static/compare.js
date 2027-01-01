const service=document.querySelector('#service'), budget=document.querySelector('#budget'), size=document.querySelector('#size');
const cards=[...document.querySelectorAll('.provider')], result=document.querySelector('#result');
const money=n=>'₹'+Math.round(n).toLocaleString('en-IN');
function compare(){
 const chosen=cards.filter(c=>c.querySelector('.pick').checked&&!c.hidden);
 result.replaceChildren();
 if(chosen.length!==2){result.textContent='Select two providers above.';return;}
 const [a,b]=chosen; const table=document.createElement('table');table.className='compare-table';
 const rows=[['Provider',a.dataset.name,b.dataset.name],['Demo price',money(+a.dataset.price),money(+b.dataset.price)],['Demo rating',a.dataset.rating,b.dataset.rating],['Area',a.dataset.location,b.dataset.location]];
 rows.forEach(row=>{const tr=document.createElement('tr');row.forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td)});table.append(tr)});const pair=document.createElement('div');pair.className='comparison-pair';[a,b].forEach(c=>{const box=document.createElement('div');box.textContent=c.dataset.name+' · '+money(+c.dataset.price)+' demo · ★ '+c.dataset.rating+' demo rating';pair.append(box)});const actions=document.createElement('tr');const head=document.createElement('td');head.textContent='Contact';actions.append(head);
 [a,b].forEach(c=>{const td=document.createElement('td');const btn=document.createElement('button');btn.type='button';btn.textContent='Contact';btn.setAttribute('aria-label','Contact '+c.dataset.name);btn.addEventListener('click',()=>openContact(c));td.append(btn);actions.append(td)});table.append(actions);result.append(pair,table);
 const note=document.createElement('p');const diff=Math.abs(+a.dataset.price-+b.dataset.price);note.textContent=diff===0?'Both have the same demo price.':money(diff)+' demo price difference. Lower price: '+(+a.dataset.price<+b.dataset.price?a.dataset.name:b.dataset.name)+'.';result.append(note);
}
function openContact(card){
 const d=card.dataset, set=(id,v)=>document.querySelector(id).textContent=v;
 set('#contact-name',d.name);set('#contact-area',d.location);set('#contact-phone',d.phone);set('#contact-email',d.email);
 const id=document.querySelector('#contact-id');if(id){if(id.value!==d.id)id.form.reset();id.value=d.id;}
 document.querySelector('#contact-box').showModal();
}
cards.forEach(c=>c.querySelector('.contact').addEventListener('click',()=>openContact(c)));
const nearArea=document.querySelector('#near-area'), nearLink=document.querySelector('#near-link');
function nearby(){const area=nearArea.value.trim();const query=service.selectedOptions[0].dataset.term+' near '+(area||'me');nearLink.href='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(query);}
[service,nearArea].forEach(e=>e.addEventListener('input',nearby));nearby();
function filter(){let count=0;const max=budget.value===''?Infinity:Number(budget.value);document.querySelector('#estimate').textContent=money(+service.selectedOptions[0].dataset.base*+size.value);cards.forEach(c=>{c.hidden=c.dataset.service!==service.value||+c.dataset.price>max;if(c.hidden)c.querySelector('.pick').checked=false;else count++});document.querySelector('#count').textContent=count+' matches'; const visible=cards.filter(c=>!c.hidden); cards.forEach(c=>{const old=c.querySelector('.recommend');if(old)old.remove()}); if(visible.length){const best=visible.reduce((a,b)=>+b.dataset.rating>+a.dataset.rating?b:a);const tag=document.createElement('div');tag.className='recommend';tag.textContent='★ Top demo rating in budget';best.querySelector('.badge-slot').append(tag)} slideIn(visible); compare()}
// Providers slide in from both sides, only when the visible list changes.
let shown='';
function slideIn(visible){const key=visible.map(c=>c.dataset.name).join('|');if(key===shown)return;shown=key;visible.forEach((c,i)=>{c.classList.remove('from-left','from-right');void c.offsetWidth;c.classList.add(i%2?'from-right':'from-left')})}

[service,budget,size].forEach(e=>e.addEventListener('input',filter));cards.forEach(c=>c.querySelector('.pick').addEventListener('change',e=>{if(cards.filter(x=>x.querySelector('.pick').checked).length>2){e.target.checked=false;alert('Choose up to two providers.')}compare()}));filter();
