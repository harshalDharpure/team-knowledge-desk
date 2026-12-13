const form = document.querySelector('#search-form');
const message = document.querySelector('#message');
const sources = document.querySelector('#sources');
const panel = document.querySelector('#answer-panel');
function payload() { return {query: document.querySelector('#query').value, profile: document.querySelector('#profile').value}; }
async function request(path) {
  const response = await fetch(path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload())});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed');
  return data;
}
form.addEventListener('submit', async event => {
  event.preventDefault(); panel.hidden = true; sources.replaceChildren(); message.textContent = 'Searching authorized sources…';
  try {
    const data = await request('/api/search');
    message.textContent = data.sources.length ? `${data.sources.length} matching source(s) for this simulated identity.` : 'No matching authorized sources found.';
    data.sources.forEach(source => {
      const card=document.createElement('article'); card.className='source';
      const id=document.createElement('small'); id.textContent=source.id;
      const title=document.createElement('h4'); title.textContent=source.title;
      const excerpt=document.createElement('p'); excerpt.textContent=source.excerpt;
      card.append(id,title,excerpt); sources.append(card);
    });
  } catch(error) { message.textContent = error.message; }
});
document.querySelector('#answer').addEventListener('click', async () => {
  panel.hidden = false; document.querySelector('#answer-text').textContent = 'Generating…';
  try {
    const data=await request('/api/answer'); document.querySelector('#answer-text').textContent=data.result.answer;
  } catch(error) { document.querySelector('#answer-text').textContent=error.message; }
});
