import urllib.request, urllib.parse, re, time
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
qs=["ollama:latest","ollama q4","gguf model","ggml","llama-cpp","llama.cpp","mistral-nemo","qwen3","deepseek-r1",
    "gemma3","kimi","minimax","glm4","llm api","llm gateway","ai gateway","model router","litellm","litellm proxy",
    "openwebui","open-webui","ollama webui","ollama gpu","nvidia api","openai proxy","claude proxy","gpt proxy",
    "api key llm","free api llm","inference server","inference api","model serving","tgi","text-generation-inference",
    "vllm openai","sglang server","ollama 11434","11434/v1","/v1/chat","/v1/models","x-api-key","bearer sk-",
    "ollama uncensored","ollama abliterated","dolphin","llama 70b","qwen 72b","mixtral","phi-4","devstral"]
seen=set(l.strip() for l in open('/tmp/freeai/ips_all.txt') if l.strip() and re.match(r'^\d',l.strip()))
new=set()
for q in qs:
    u="https://www.shodan.io/search?query="+urllib.parse.quote(q)
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25).read().decode('utf-8','replace')
    except Exception as e:
        print(q,"ERR",str(e)[:40]); time.sleep(4); continue
    ips=re.findall(r'/host/(\d+\.\d+\.\d+\.\d+)',h)
    fresh=[i for i in dict.fromkeys(ips) if i not in seen]
    seen.update(ips); new.update(fresh)
    tot=re.search(r'Total Results\s*([\d,]+)',re.sub(r'<[^>]+>',' ',h))
    print(f"{q:<30} tot={tot.group(1) if tot else '?':<8} new={len(fresh)}", flush=True)
    time.sleep(2.5)
open('/tmp/freeai/ips_all.txt','w').write("\n".join(sorted(seen)))
open('/tmp/freeai/ips_wave3.txt','w').write("\n".join(sorted(new)))
print("total",len(seen),"new",len(new))
