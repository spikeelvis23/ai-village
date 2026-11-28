import asyncio,subprocess,time,sys,base64,os
from playwright.async_api import async_playwright
from PIL import Image
IDS=['townhall','spike','sammie','moneybagyo','scouty','malik','claudy','blandsheep','ramen','arcade','workshop','trading','family','outreach']
ids=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else IDS
ss=float(sys.argv[2]) if len(sys.argv)>2 else 1
out=sys.argv[3] if len(sys.argv)>3 else '/tmp/r3d'
W=int(sys.argv[4]) if len(sys.argv)>4 else 1920
os.makedirs(out,exist_ok=True)
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8765'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
            pg=await b.new_page(); pg.set_default_timeout(600000)
            pg.on('pageerror',lambda e:print('PAGEERROR',e)); pg.on('console',lambda m:print('console',m.text) if m.type=='error' else None)
            await pg.goto('http://localhost:8765/render.html'); await pg.wait_for_function('window.ready===true',timeout=30000)
            for i in ids:
                t=time.time()
                try:
                    url=await pg.evaluate(f"renderRoom('{i}',{ss},{W})")
                    open(f'{out}/{i}.jpg','wb').write(base64.b64decode(url.split(',')[1])); print(i,round(time.time()-t,1),'s')
                except Exception as e: print('FAIL',i,str(e)[:400])
    finally: srv.kill()
asyncio.run(main())
# contact sheets, 2 across
have=[i for i in ids if os.path.exists(f'{out}/{i}.jpg')]
for n in range(0,len(have),4):
    sh=Image.new('RGB',(1448,968),'black')
    for j,i in enumerate(have[n:n+4]): sh.paste(Image.open(f'{out}/{i}.jpg').resize((720,480),Image.LANCZOS),(2+(j%2)*724,2+(j//2)*484))
    sh.save(f'{out}/sheet{n//4+1}.png')
