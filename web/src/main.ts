import "./style.css";

type Issue = {number:number;title:string;url:string;repository:string;author:string;labels:string[];comments:number;score:number;reasons:string[]};
type Payload = {version:number;issues:Issue[]};
const app=document.querySelector<HTMLDivElement>("#app")!;
let issues:Issue[]=[],query="",minimum=0;

app.innerHTML=`<div class="shell">
  <header class="topbar"><a class="brand" href="#"><span class="brand-mark">◈</span> IssueCompass</a><a class="github-link" href="https://github.com/praveendesk003-debug/issuecompass">GitHub <span>↗</span></a></header>
  <main><section class="hero"><div class="eyebrow"><span class="pulse"></span> OPEN SOURCE, OPEN DOORS</div>
    <h1>Your next contribution<br><em>starts here.</em></h1>
    <p class="lede">Find issues with clear context, a welcoming label, and recent maintainer activity. Every score comes with its reasons.</p>
    <div class="hero-actions"><label class="load-button" for="file-input">↥ &nbsp; Load scan JSON</label><input id="file-input" type="file" accept="application/json,.json" /><button class="paste-button" id="paste-button">⌘ &nbsp; Paste JSON</button></div>
    <p class="local-note">Your scan stays in this browser. Nothing is uploaded.</p></section>
  <section class="workspace" aria-live="polite"><div class="section-heading"><div><div class="eyebrow muted">THE SHORTLIST</div><h2 id="result-title">Ready when you are</h2></div><span class="count" id="count">0 issues</span></div>
    <div class="toolbar"><label class="search"><span>⌕</span><input id="search" placeholder="Search repositories, titles, labels…" aria-label="Search issues" /></label><label class="score-filter">Minimum score <select id="minimum"><option value="0">Any</option><option value="40">40+</option><option value="60">60+</option><option value="80">80+</option></select></label></div>
    <div id="cards" class="cards"><div class="empty"><div class="empty-icon">✳</div><h3>Bring your shortlist into focus</h3><p>Run <code>issuecompass scan OWNER/REPO --format json --output issues.json</code>, then load the file here.</p><a href="https://github.com/praveendesk003-debug/issuecompass#quick-start">Get the CLI ↗</a></div></div>
  </section></main><footer><span>Built for the people who make open source.</span><span>Transparent by design · <a href="https://github.com/praveendesk003-debug/issuecompass">Contribute on GitHub ↗</a></span></footer></div>`;

const esc=(value:string)=>value.replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]!));
const cards=document.querySelector<HTMLElement>("#cards")!;
function render(){
  const q=query.toLowerCase();
  const visible=issues.filter(i=>i.score>=minimum&&[i.title,i.repository,...i.labels].join(" ").toLowerCase().includes(q)).sort((a,b)=>b.score-a.score);
  document.querySelector("#count")!.textContent=`${visible.length} ${visible.length===1?"issue":"issues"}`;
  document.querySelector("#result-title")!.textContent=issues.length?"A good place to begin":"Ready when you are";
  if(!issues.length)return;
  if(!visible.length){cards.innerHTML=`<div class="empty"><div class="empty-icon">⌕</div><h3>No matches this time</h3><p>Try another search or lower the minimum score.</p></div>`;return;}
  cards.innerHTML=visible.map(i=>`<article class="issue-card"><div class="card-top"><div class="repo-name"><span class="repo-dot">●</span>${esc(i.repository)} <span class="issue-number">#${i.number}</span></div><div class="score" aria-label="Approachability score ${i.score} out of 100"><strong>${i.score}</strong><span>/100</span></div></div>
    <h3><a href="${esc(i.url)}" target="_blank" rel="noreferrer">${esc(i.title)} <span aria-hidden="true">↗</span></a></h3><div class="labels">${i.labels.slice(0,4).map(label=>`<span class="label">${esc(label)}</span>`).join("")}</div>
    <details><summary>Why this score <span>⌄</span></summary><ul>${i.reasons.map(reason=>`<li>${esc(reason)}</li>`).join("")}</ul></details><div class="card-foot"><span>◌ ${i.comments} comments</span><span>by ${esc(i.author)}</span></div></article>`).join("");
}
function loadPayload(raw:string){const data=JSON.parse(raw) as Payload;if(data.version!==1||!Array.isArray(data.issues))throw new Error("Expected IssueCompass JSON with version 1 and an issues array.");issues=data.issues;render();}
document.querySelector<HTMLInputElement>("#file-input")!.addEventListener("change",async event=>{const file=(event.currentTarget as HTMLInputElement).files?.[0];if(!file)return;try{loadPayload(await file.text());}catch(error){alert(error instanceof Error?error.message:"Could not read JSON file.");}});
document.querySelector<HTMLInputElement>("#search")!.addEventListener("input",event=>{query=(event.currentTarget as HTMLInputElement).value;render();});
document.querySelector<HTMLSelectElement>("#minimum")!.addEventListener("change",event=>{minimum=Number((event.currentTarget as HTMLSelectElement).value);render();});
document.querySelector<HTMLButtonElement>("#paste-button")!.addEventListener("click",()=>{const raw=prompt("Paste the JSON output from issuecompass scan:");if(!raw)return;try{loadPayload(raw);}catch(error){alert(error instanceof Error?error.message:"Could not read JSON.");}});
