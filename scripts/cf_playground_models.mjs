import { randomUUID } from "node:crypto";
const room = "playground-" + randomUUID().replace(/-/g,"").slice(0,25);
const ws = new WebSocket(`wss://playground.ai.cloudflare.com/agents/playground/${room}?_pk=${randomUUID()}`, {
  headers: { "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36" }
});
ws.onopen = () => {
  ws.send(JSON.stringify({type:"cf_agent_stream_resume_request",probeId:"p1"}));
  ws.send(JSON.stringify({type:"rpc",id:"getm",method:"getModels",args:[]}));
};
ws.onmessage = (e) => {
  let j; try { j = JSON.parse(String(e.data)); } catch { return; }
  if (j.type === "rpc" && j.id === "getm" && j.result) {
    console.log(j.result.map(m=>m.name).join("\n"));
    ws.close(); process.exit(0);
  }
};
setTimeout(()=>{ console.error("timeout"); process.exit(1); }, 15000);
