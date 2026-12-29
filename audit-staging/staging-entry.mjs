import {stagedPreview,crawl,urlOf,cors,bounded} from './worker.mjs';
const origin='https://deoxysaryan.github.io';
export default {async fetch(req,env){
 if(req.headers.get('Origin')!==origin)return cors(403,{error:'Staging only.'},null);
 const path=new URL(req.url).pathname;
 if(!['/health','/audit'].includes(path))return cors(404,{error:'Not found.'},origin);
 if(req.method==='OPTIONS')return cors(204,null,origin);
 const headers={'Origin':origin,'Content-Type':'application/json'};
 if(path==='/health'&&req.method==='GET'){
   const response=await env.PROVIDER.fetch('https://audit.internal/health',{headers});
   const j=await response.json();return cors(response.status,{...j,reportMode:'verified-third-v2'},origin);
 }
 if(req.method!=='POST'||path!=='/audit')return cors(405,{error:'Use the staging form.'},origin);
 try{
   const data=await bounded(req,9000),root=urlOf(JSON.parse(data).url);
   const response=await env.PROVIDER.fetch('https://audit.internal/audit',{method:'POST',headers,body:data});
   if(!response.ok)return cors(response.status,await response.json(),origin);
   const p=await response.json();
   if(Number.isInteger(p.totalFindings))return cors(200,p,origin);
   const seo=p.coverage.checked||p.coverage.unavailable?await crawl(root.href):{pages:[],discovered:p.coverage.discovered,warnings:p.notes};
   const geo=p.geo?.state==='measured'?{state:'unavailable',reason:'A cited destination was returned without the answer excerpt. Citation not verified.'}:p.geo;
   const back={...p.backlinks,endpoint:'https://www.getcrawly.com/api'};
   return cors(200,stagedPreview(root,seo,geo,back,p.maps),origin);
 }catch{return cors(502,{error:'The staging audit could not finish. No verified report was issued.'},origin)}
}};
