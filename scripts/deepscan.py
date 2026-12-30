import json,urllib.request,concurrent.futures
hosts=["157.245.193.55","207.148.73.210","45.32.114.54","95.216.194.135","192.12.16.116","192.12.198.19","192.12.199.68","192.12.201.208","217.77.11.55","84.247.153.104","3.114.7.114","43.157.226.37","48.80.108.0"]
hosts=[h for h in hosts if h!="48.80.108.0"]
ports=[3001,3002,4000,5000,5001,7860,7861,8001,8008,8081,8082,8083,8084,8085,8086,8088,8089,8090,8188,8443,8888,9000,9001,9090,9200,10000,12345,11435,18789,1337,5002,5003,5004,7777,6006]
def probe(a):
    ip,p=a
    for s in ("http",""):
        u=f"{s}://{ip}:{p}/v1/models"
        try:
            r=urllib.request.Request(u,headers={"User-Agent":"curl/8"})
            with urllib.request.urlopen(r,timeout=6) as resp:
                b=resp.read().decode('utf-8','replace')
            if '"data"' in b or '"models"' in b:
                try:
                    ids=[x.get('id') for x in json.loads(b).get('data',[])][:6]
                except Exception: ids=[]
                return f"{ip}:{p} models={len(ids)} {ids}"
        except Exception: pass
    return None
tasks=[(ip,p) for ip in hosts for p in ports]
with concurrent.futures.ThreadPoolExecutor(80) as ex:
    for r in ex.map(probe,tasks):
        if r: print(r,flush=True)
