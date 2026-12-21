import {initial,legal,apply,key,status,notation} from './web/engine.mjs';
import {randomBytes} from 'node:crypto';
const rooms=new Map();const token=()=>randomBytes(18).toString('hex');
function clean(){let now=Date.now();for(let [id,r] of rooms)if(now-r.updated>6*3600000)rooms.delete(id);}
function view(r,t){let side=t===r.white?'w':t===r.black?'b':null;if(!side)throw Error('Invalid room token');return {id:r.id,side,ready:!!r.black,version:r.moves.length,state:r.state,moves:r.moves,keys:r.keys,result:r.result,players:r.players};}
export function roomApi(req,res,body){let send=(code,obj)=>{res.writeHead(code,{'Content-Type':'application/json','Cache-Control':'no-store'});res.end(JSON.stringify(obj));};try{clean();let u=new URL(req.url,'http://localhost'),p=u.pathname.split('/').filter(Boolean);let b=body||{};if(req.method!=='POST')return send(405,{error:'POST required'});
 if(p[2]==='create'){if(rooms.size>=200)return send(503,{error:'Room capacity reached'});let id=token().slice(0,8).toUpperCase(),t=token(),s=initial(),r={id,white:t,black:null,state:s,moves:[],keys:[key(s)],result:null,players:{w:String(b.name||'White').slice(0,24),b:'Waiting'},updated:Date.now()};rooms.set(id,r);return send(200,{...view(r,t),token:t});}
 let r=rooms.get((p[2]||'').toUpperCase());if(!r)return send(404,{error:'Room not found or expired'});
 if(p[3]==='join'){if(r.black)return send(409,{error:'Room is full'});let t=token();r.black=t;r.players.b=String(b.name||'Black').slice(0,24);r.updated=Date.now();return send(200,{...view(r,t),token:t});}
 let t=b.token;if(!t||t!==r.white&&t!==r.black)return send(403,{error:'Invalid room token'});let side=t===r.white?'w':'b';
 if(p[3]==='state')return send(200,view(r,t));
 if(p[3]==='move'){if(!r.black||r.result||r.state.turn!==side||b.version!==r.moves.length)return send(409,{error:'Not your turn or stale position'});let m=legal(r.state).find(m=>m.from===b.move?.from&&m.to===b.move?.to&&m.promotion===b.move?.promotion);if(!m)return send(400,{error:'Illegal move'});let san=notation(r.state,m);r.moves.push({move:m,san});r.state=apply(r.state,m);r.keys.push(key(r.state));let result=status(r.state,r.keys);if(result.over)r.result=result;r.updated=Date.now();return send(200,view(r,t));}
 if(p[3]==='resign'){if(!r.result&&r.black){r.result={over:true,result:'Resignation',winner:side==='w'?'b':'w'};r.updated=Date.now();}return send(200,view(r,t));}return send(404,{error:'Unknown action'});
 }catch(e){return send(400,{error:e.message});}}
