async function post(url){try{const r=await fetch(url,{method:'POST'});const d=await r.json();if(!r.ok)throw new Error(d.detail||'Request failed');toast(d.message||'Action recorded in simulation');if(d.state?.phase){const p=document.getElementById('phase');if(p)p.textContent=d.state.phase.toUpperCase()}if(url.includes('/scenario/reset')||url.includes('/scenario/start')||url.includes('/phase/blue'))setTimeout(()=>location.reload(),450);return d}catch(e){toast(e.message);return null}}
async function simulate(a){const d=await post('/api/simulate/'+a);if(d?.ok)setTimeout(()=>location.reload(),450)}
async function respond(a){const d=await post('/api/response/'+a);if(d?.ok)setTimeout(()=>location.reload(),450)}
function toast(t){const el=document.getElementById('toast');if(!el)return;el.textContent=t;el.style.display='block';clearTimeout(window.toastTimer);window.toastTimer=setTimeout(()=>el.style.display='none',4800)}
const tf=document.getElementById('termform');if(tf)tf.addEventListener('submit',async e=>{e.preventDefault();const input=document.getElementById('cmd'),out=document.getElementById('termout'),cmd=input.value.trim();if(!cmd)return;out.textContent+=`\noperator@mgx:~$ ${cmd}\n`;try{const r=await fetch('/api/terminal',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:cmd})});const d=await r.json();out.textContent+=d.output+'\n'}catch(_){out.textContent+='Simulator unavailable\n'}input.value='';out.scrollTop=out.scrollHeight});
function filterDirectory(){const el=document.getElementById('directorySearch');if(!el)return;const q=el.value.toLowerCase();document.querySelectorAll('#directory .person').forEach(x=>x.style.display=x.textContent.toLowerCase().includes(q)?'block':'none')}
function filterEvents(){const el=document.getElementById('eventSearch');if(!el)return;const q=el.value.toLowerCase();document.querySelectorAll('#events .event').forEach(x=>x.style.display=x.dataset.search.includes(q)?'flex':'none')}
async function viewFile(name){try{const r=await fetch('/api/files/'+encodeURIComponent(name));const d=await r.json();document.getElementById('fileTitle').textContent=name;document.getElementById('filePreview').textContent=d.content||d.detail||'Unavailable'}catch(_){toast('Unable to load synthetic file')}}

const mockLoginForm=document.getElementById('mockLoginForm');
if(mockLoginForm)mockLoginForm.addEventListener('submit',async e=>{e.preventDefault();try{const r=await fetch('/api/identity/mock-login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:document.getElementById('mockUsername').value,password:document.getElementById('mockPassword').value})});const d=await r.json();if(!r.ok)throw new Error(d.detail||'Sign-in failed');toast(d.message);setTimeout(()=>location.reload(),500)}catch(err){toast(err.message)}});

async function submitHelpdeskRoleplay(){
  const selected=document.querySelector('input[name="helpdeskApproach"]:checked');
  if(!selected){toast('Choose a role-play branch first.');return}
  try{
    const r=await fetch('/api/helpdesk/roleplay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({approach:selected.value})});
    const d=await r.json();if(!r.ok)throw new Error(d.detail||'Role-play failed');
    toast(d.message||'Role-play recorded');setTimeout(()=>location.reload(),650);
  }catch(e){toast(e.message)}
}
