(async () => {
  const models=["gpt-6.1-terra","gpt-6-luna","gpt-5.4-mini","gpt-6.2-sol","claude-sonnet-5-5","claude-haiku-5-5","claude-opus-5-5","mistral-small-2603","tinfoil/gpt-oss-120b","tinfoil/gemma4-31b"];
  const out=[];
  for (const m of models) {
    try {
      const st = await fetch("https://duckduckgo.com/duckchat/v1/status",{headers:{"x-vqd-accept":"1"},credentials:"include"});
      const vh = st.headers.get("x-vqd-hash-1");
      if(!vh){ out.push([m,"no-hash"]); continue; }
      let payload;
      try { const fn = eval(atob(vh)); payload = await (typeof fn==="function"?fn():fn); } catch(e){ out.push([m,"solve-err "+String(e).slice(0,60)]); continue; }
      if(!payload || !payload.client_hashes){ out.push([m,"solve-bad"]); continue; }
      const r = await fetch("https://duckduckgo.com/duckchat/v1/chat",{method:"POST",credentials:"include",
        headers:{"Content-Type":"application/json","Accept":"text/event-stream","x-vqd-accept":"1","X-Vqd-Hash-1":btoa(JSON.stringify(payload))},
        body: JSON.stringify({model:m,messages:[{role:"user",content:[{type:"text",text:"Reply with exactly: OK"}]}],canUseTools:false,reasoningEffort:"none"})});
      const t = await r.text();
      let msg=null, mm; const re=/"message":"(.*?)"/g;
      while((mm=re.exec(t))) msg=mm[1];
      out.push([m, r.status, msg ? msg.slice(0,60) : t.slice(0,120)]);
    } catch(e){ out.push([m,"err "+String(e).slice(0,60)]); }
    await new Promise(r=>setTimeout(r,2000));
  }
  return JSON.stringify(out);
})()
