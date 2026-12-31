// Прямой WS к Cloudflare AI Playground без браузера (проверка, что TLS не режет)
import { randomUUID } from "node:crypto";
const model = process.argv[2] || "@cf/openai/gpt-oss-120b";
const room = "playground-" + randomUUID().replace(/-/g,"").slice(0,25);
const chatId = "chat" + randomUUID().slice(0,8);
const ws = new WebSocket(`wss://playground.ai.cloudflare.com/agents/playground/${room}?_pk=${randomUUID()}`, {
  headers: { "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36", "Origin": "https://playground.ai.cloudflare.com" }
});
let out = [];
ws.onopen = () => {
  ws.send(JSON.stringify({type:"cf_agent_stream_resume_request",probeId:"p1"}));
  ws.send(JSON.stringify({type:"rpc",id:"cfg1",method:"setConfig",args:[{model,temperature:0,stream:true}]}));
  setTimeout(()=>ws.send(JSON.stringify({id:chatId,init:{method:"POST",body:JSON.stringify({messages:[{role:"user",parts:[{type:"text",text:"Reply with exactly: OK"}],id:"m1"}],trigger:"submit-message"})},type:"cf_agent_use_chat_request"})), 400);
};
ws.onmessage = (e) => {
  let j; try { j = JSON.parse(String(e.data)); } catch { return; }
  if (j.type === "cf_agent_use_chat_response") {
    let b = {}; try { b = JSON.parse(j.body); } catch {}
    if (b.type === "text-delta") out.push(b.delta);
    if (b.type === "finish" || j.done) { console.log(model, "->", JSON.stringify(out.join(""))); ws.close(); process.exit(0); }
  }
};
ws.onerror = (e) => { console.error("ERR", e.message || e); process.exit(1); };
setTimeout(()=>{ console.log(model, "-> timeout", JSON.stringify(out.join(""))); process.exit(0); }, 20000);
