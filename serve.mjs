import http from 'node:http';
import {readFileSync} from 'node:fs';
const pages = new Map(["/", "/reference/index.html", "/reference/tide.js", "/reference/tide.css"].map(path=>{
 const file=path==='/'?'/reference/index.html':path;
 const type={html:'text/html',js:'text/javascript',css:'text/css'}[file.split('.').pop()];
 return [path,{type,data:readFileSync(new URL('.'+file,import.meta.url))}];
}));
const server=http.createServer((req,res)=>{
 if(req.url==='/')return res.writeHead(302,{Location:'/reference/index.html'}).end();
 const page=pages.get(req.url==='/'?'/reference/index.html':req.url.split('?')[0]);
 if(!page || !['GET','HEAD'].includes(req.method))return res.writeHead(404).end();
 res.writeHead(200,{'Content-Type':page.type+'; charset=utf-8','Cache-Control':'no-store',
 'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src data:"});
 res.end(page.data);
});
server.listen(0,'127.0.0.1',()=>console.log('http://127.0.0.1:'+server.address().port+'/reference/index.html'));
if(!process.stdin.isTTY)process.stdin.on('data',data=>{if(data.toString().trim()==='stop')server.close(()=>process.exit(0))});
