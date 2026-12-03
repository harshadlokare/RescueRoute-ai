const nodes={A:[70,190],B:[230,190],C:[390,190],D:[70,370],E:[230,370],F:[390,370],H1:[530,280]};
const roads={R1:["A","B"],R2:["B","C"],R3:["A","D"],R4:["D","E"],R5:["B","E"],R6:["C","F"],R7:["E","F"],R8:["C","H1"],R9:["F","H1"],R10:["E","H1"],R11:["D","F"]};
let lastState=null;
function drawBase(){
 const g=document.getElementById("roads"),n=document.getElementById("nodes");
 g.innerHTML=Object.entries(roads).map(([id,[a,b]])=>`<line id="line-${id}" class="road" x1="${nodes[a][0]}" y1="${nodes[a][1]}" x2="${nodes[b][0]}" y2="${nodes[b][1]}"><title>${id}</title></line>`).join("");
 n.innerHTML=Object.entries(nodes).map(([id,[x,y]])=>`<g class="node"><circle cx="${x}" cy="${y}" r="18"/><text x="${x}" y="${y+4}">${id}</text>${id==="H1"?`<text class="hospital" x="${x}" y="${y-28}">✚</text>`:""}</g>`).join("");
}
async function post(url){try{const r=await fetch(url,{method:"POST"});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Request failed");await refresh()}catch(e){alert(e.message)}}
function paint(state){
 lastState=state;
 document.getElementById("road-count").textContent=Object.keys(state.roads).length;
 document.getElementById("event-count").textContent=state.event_count;
 document.getElementById("ambulance-status").textContent=state.ambulance.dispatched?"EN ROUTE":"STANDBY";
 const decision=state.latest_decision;
 document.getElementById("route-status").textContent=decision?decision.action.replaceAll("_"," "):"AWAITING";
 Object.keys(roads).forEach(id=>{const el=document.getElementById("line-"+id),r=state.roads[id];el?.classList.remove("hot","blocked");if(r?.blocked)el?.classList.add("blocked");else if((r?.congestion_pct||0)>70)el?.classList.add("hot")});
 document.getElementById("road-grid").innerHTML=Object.entries(state.roads).sort().map(([id,r])=>{const pct=r.congestion_pct||0;const cls=r.blocked?"bad":pct>80?"bad":pct>60?"warn":"";return `<div class="road-card"><strong>${id} ${r.blocked?"· BLOCKED":""}</strong><span>${r.vehicle_count??0} vehicles · ${r.average_speed_kmh??"--"} km/h</span><span>Congestion ${pct}%</span><div class="bar"><b class="${cls}" style="width:${pct}%"></b></div></div>`}).join("");
 document.getElementById("decision").className="decision"+(decision?"":" empty");
 document.getElementById("decision").textContent=decision?`ACTION: ${decision.action}\nROUTE: ${decision.route.join(" → ")||"No safe route"}\nESTIMATED ETA: ${decision.eta_minutes??"N/A"} min\nSTATUS: ${decision.status}\n\n${decision.reason}`:"Waiting for an emergency dispatch…";
 document.getElementById("incidents").innerHTML=state.incidents.length?state.incidents.slice(-5).reverse().map(i=>`• ${i.type} on ${i.road_id} · ${i.severity}`).join("<br>"):"No incidents reported.";
}
async function refresh(){try{const r=await fetch("/api/state");paint(await r.json())}catch(e){console.warn(e)}}
drawBase();refresh();setInterval(refresh,1000);
