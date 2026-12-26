#!/usr/bin/env python3
"""JK Control local OSC bridge. Python 3.9+, no third-party packages."""
import argparse, ipaddress, json, secrets, socket, threading, re, hmac
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--target',default='127.0.0.1',help='grandMA3 OSC IPv4 address')
p.add_argument('--osc-port',type=int,default=8000)
p.add_argument('--http-port',type=int,default=8766)
p.add_argument('--prefix',default='',help='Optional MA3 OSC prefix without slash')
args=p.parse_args()
target=str(ipaddress.IPv4Address(args.target))
if not 1<=args.osc_port<=65535 or not 1<=args.http_port<=65535:
    p.error('Invalid port')
if args.prefix and not re.fullmatch(r'[A-Za-z0-9_-]+',args.prefix):
    p.error('Invalid OSC prefix')
root=Path(__file__).resolve().parent
if not (root/'index.html').exists():
    p.error('Save index.html beside bridge.py before starting.')
token=secrets.token_urlsafe(32)
sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
lock=threading.RLock()
flashes={}
address=('/'+args.prefix if args.prefix else '')+'/cmd'
def pad(s):
    b=s.encode('utf-8')+b'\0'
    return b+b'\0'*((-len(b))%4)
def osc(command):
    sock.sendto(pad(address)+pad(',s')+pad(command),(target,args.osc_port))
def release(key):
    with lock:
        timer=flashes.pop(key,None)
        if timer:
            timer.cancel()
            osc('Flash Unpress Page '+key)
def transmit(command):
    with lock:
        m=re.fullmatch(r'(Flash|Unflash) Page (\d+\.\d+)',command)
        if m:
            action,key=m.groups()
            if action=='Unflash':
                release(key)
            else:
                release(key)
                osc('Flash Press Page '+key)
                timer=threading.Timer(5,release,args=(key,))
                timer.daemon=True
                flashes[key]=timer
                timer.start()
        else:
            osc(command)
class Handler(BaseHTTPRequestHandler):
    def local(self):
        a=ipaddress.ip_address(self.client_address[0])
        return a.is_private or a.is_loopback
    def reply(self,code,data,kind='application/json'):
        if isinstance(data,dict): data=json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        self.wfile.write(data)
    def host_ok(self):
        host=self.headers.get('Host','')
        h=host.split(':')[0]
        try:
            a=ipaddress.IPv4Address(h)
            return a.is_private or a.is_loopback
        except ValueError:
            return h=='localhost' or h.endswith('.local')
    def do_GET(self):
        if not self.local() or not self.host_ok():
            return self.reply(403,{'error':'Private network only'})
        if self.path=='/api/status':
            return self.reply(200,{'service':'jk-osc-bridge','target':target,'port':args.osc_port,'token':token})
        allowed={'/':('index.html','text/html; charset=utf-8'),'/index.html':('index.html','text/html; charset=utf-8'),'/bridge.py':('bridge.py','text/plain; charset=utf-8'),'/README.txt':('README.txt','text/plain; charset=utf-8')}
        entry=allowed.get(self.path)
        if not entry or not (root/entry[0]).is_file():
            return self.reply(404,{'error':'Not found'})
        return self.reply(200,(root/entry[0]).read_bytes(),entry[1])
    def do_POST(self):
        if not self.local() or not self.host_ok() or self.path!='/api/command':
            return self.reply(403,{'error':'Forbidden'})
        origin=self.headers.get('Origin','')
        expected='http://'+self.headers.get('Host','')
        if origin!=expected or not hmac.compare_digest(self.headers.get('X-JK-Token',''),token):
            return self.reply(403,{'error':'Invalid origin or session'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096: raise ValueError('Invalid request size')
            command=json.loads(self.rfile.read(length))['command']
            if not isinstance(command,str) or not 0<len(command)<=1000 or any(ord(c)<32 for c in command):
                raise ValueError('Invalid command')
            transmit(command)
            return self.reply(200,{'sent':True,'acknowledged':False})
        except (ValueError,KeyError,TypeError,OSError) as e:
            return self.reply(400,{'error':str(e)})
    def log_message(self,fmt,*args):
        if self.path!='/api/command': super().log_message(fmt,*args)
server=ThreadingHTTPServer(('0.0.0.0',args.http_port),Handler)
print('JK Control bridge ready on port',args.http_port,flush=True)
print('OSC destination:',target,args.osc_port,'address:',address,flush=True)
print('Open http://<PC-LAN-IP>:'+str(args.http_port)+'/ from the tablet or phone.')
print('Trusted private network only. Never port-forward this service. Ctrl+C to stop.')
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    with lock:
        for key in list(flashes): release(key)
    server.server_close()
    sock.close()
