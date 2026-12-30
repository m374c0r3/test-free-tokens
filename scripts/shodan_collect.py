import urllib.request, urllib.parse, re, time, json, os
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
qs=["ollama run","ollama serve","ollama api","ollama docker","ollama whisper","ollama llama3",
    "ollama qwen","ollama mistral","ollama deepseek","ollama gemma","ollama phi","ollama codellama",
    "vllm","sglang","lmdeploy","text-generation-webui","koboldcpp","tabbyapi","xinfer","llama-server",
    "llamacpp server","llama.cpp server","openai-compatible","openai compatible api","chat completions",
    "bearer token openai","ngrok ollama","gradio chat","streamlit ollama","localai api",
    "huggingface inference","nvidia nim","gpt4free","openrouter proxy","new-api","one-api",
    "new api relay","kimi api","qwen api","deepseek api","glm api"]
seen=set()
if os.path.exists('/tmp/freeai/ips_all.txt'):
    seen=set(l.strip() for l in open('/tmp/freeai/ips_all.txt') if l.strip())
new=set()
for q in qs:
    u="https://www.shodan.io/search?query="+urllib.parse.quote(q)
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode('utf-8','replace')
    except Exception as e:
        print(q,"ERR",str(e)[:50]); time.sleep(3); continue
    ips=re.findall(r'/host/(\d+\.\d+\.\d+\.\d+)',h)
    fresh=[i for i in dict.fromkeys(ips) if i not in seen]
    seen.update(ips); new.update(fresh)
    tot=re.search(r'Total Results\s*([\d,]+)',re.sub(r'<[^>]+>',' ',h))
    print(f"{q:<22} tot={tot.group(1) if tot else '?':<7} new={len(fresh)}")
    time.sleep(2)
open('/tmp/freeai/ips_all.txt','w').write("\n".join(sorted(seen)))
open('/tmp/freeai/ips_new.txt','w').write("\n".join(sorted(new)))
print("total",len(seen),"new",len(new))
