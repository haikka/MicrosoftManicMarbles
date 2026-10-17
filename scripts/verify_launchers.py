#!/usr/bin/env python3
"""Exercise the shared launcher HTTP server without opening a browser.

Mac wrappers receive shell syntax checks. Windows wrappers are inspected only;
this Mac cannot prove Windows command-shell/interpreter/browser behavior.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,subprocess,threading,urllib.request
root=Path(__file__).resolve().parents[1];app=root/'outputs/browser';parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--portable',type=Path,help='Also verify this extracted marbles-browser folder');args=parser.parse_args();folders=[app]+([args.portable.resolve()] if args.portable else []);rows=[]
for folder in folders:
 spec=importlib.util.spec_from_file_location('marbles_launch',folder/'launch.py');launch=importlib.util.module_from_spec(spec);spec.loader.exec_module(launch)
 server=launch.create_server();thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  assert server.server_address[0]=='127.0.0.1' and server.server_port>0
  for name,content_type in [('index.html','text/html'),('app.mjs','text/javascript'),('audio.mjs','text/javascript'),('assets/APETE2.png','image/png'),('assets/ASCHRECK2.png','image/png'),('assets/BURP.wav','audio/')]:
   with urllib.request.urlopen(f'http://127.0.0.1:{server.server_port}/{name}') as response:
    data=response.read();assert response.status==200;assert response.headers['Content-Type'].startswith(content_type);assert response.headers['Cache-Control']=='no-store';assert data==(folder/name).read_bytes();rows.append({'folder':str(folder.relative_to(root)),'path':name,'status':response.status,'mime':response.headers['Content-Type'],'cacheControl':response.headers['Cache-Control'],'sha256':hashlib.sha256(data).hexdigest()})
 finally:server.shutdown();server.server_close();thread.join()
wrappers=[]
for folder in [root,*folders]:
 mac=folder/'Start Marbles.command';windows=folder/'Start Marbles.bat';assert mac.is_file() and windows.is_file();subprocess.run(['bash','-n',str(mac)],check=True);wrappers.append({'mac':str(mac.relative_to(root)),'macShellSyntax':'pass','windows':str(windows.relative_to(root)),'windowsExecution':'not available on this host'})
report={'scope':__doc__,'loopbackEphemeralPort':True,'http':rows,'wrappers':wrappers,'windowsHostExecution':False};(root/'analysis/launcher_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'httpChecks':len(rows),'byteExact':True,'moduleMime':True,'noStore':True,'macWrappersShellSyntax':len(wrappers),'windowsHostExecution':False}))
