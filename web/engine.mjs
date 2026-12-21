// Shared chess rules. Board indices run a8=0 to h1=63. Uppercase is white.
export const color=p=>!p?null:p===p.toUpperCase()?'w':'b';
export const opposite=c=>c==='w'?'b':'w';
const inside=(r,c)=>r>=0&&r<8&&c>=0&&c<8;
const dirs=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
const knight=[[2,1],[2,-1],[-2,1],[-2,-1],[1,2],[1,-2],[-1,2],[-1,-2]];
export const square=i=>'abcdefgh'[i%8]+(8-Math.floor(i/8));
export function initial(){return {board:[...'rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR'].map(p=>p==='.'?null:p),turn:'w',rights:'KQkq',ep:-1,half:0,full:1};}
export function attacked(s,i,by){let r=i>>3,c=i%8,b=s.board;
 for(const [dr,dc] of knight){let a=r+dr,d=c+dc;if(inside(a,d)&&b[a*8+d]===(by==='w'?'N':'n'))return true;}
 let pr=r+(by==='w'?1:-1);for(let dc of [-1,1])if(inside(pr,c+dc)&&b[pr*8+c+dc]===(by==='w'?'P':'p'))return true;
 for(let k=0;k<8;k++){let [dr,dc]=dirs[k],a=r+dr,d=c+dc,n=1;while(inside(a,d)){let p=b[a*8+d];if(p){if(color(p)===by){let t=p.toLowerCase();if(t==='q'||(k<4&&t==='r')||(k>=4&&t==='b')||(n===1&&t==='k'))return true;}break;}a+=dr;d+=dc;n++;}}
 return false;
}
export function check(s,c=s.turn){let i=s.board.indexOf(c==='w'?'K':'k');return i<0||attacked(s,i,opposite(c));}
function pseudo(s){let out=[],b=s.board,c=s.turn;
 const add=(f,t,extra={})=>{if(b[t]&&b[t].toLowerCase()==='k')return; if(b[f].toLowerCase()==='p'&&(t<8||t>=56)){for(let p of ['q','r','b','n'])out.push({from:f,to:t,promotion:p,...extra});}else out.push({from:f,to:t,...extra});};
 for(let f=0;f<64;f++){let p=b[f];if(color(p)!==c)continue;let t=p.toLowerCase(),r=f>>3,col=f%8;
 if(t==='p'){let dr=c==='w'?-1:1,n=r+dr;if(inside(n,col)&&!b[n*8+col]){add(f,n*8+col);if(r===(c==='w'?6:1)&&!b[(r+2*dr)*8+col])add(f,(r+2*dr)*8+col);}for(let dc of [-1,1])if(inside(n,col+dc)){let j=n*8+col+dc;if(b[j]&&color(b[j])!==c)add(f,j);else if(j===s.ep&&!b[j]&&b[j+(c==='w'?8:-8)]===(c==='w'?'p':'P'))add(f,j,{ep:true});}continue;}
 if(t==='n'){for(let [dr,dc] of knight){let a=r+dr,d=col+dc;if(inside(a,d)&&color(b[a*8+d])!==c)add(f,a*8+d);}continue;}
 for(let k=0;k<8;k++){if(t==='r'&&k>=4||t==='b'&&k<4)continue;let [dr,dc]=dirs[k],a=r+dr,d=col+dc;while(inside(a,d)){let j=a*8+d;if(color(b[j])===c)break;add(f,j);if(b[j]||t==='k')break;a+=dr;d+=dc;}}
 if(t==='k'){let home=c==='w'?60:4,rook=c==='w'?'R':'r',ks=c==='w'?'K':'k',qs=c==='w'?'Q':'q';if(f===home&&!check(s,c)){for(let [right,rf,step] of [[ks,home+3,1],[qs,home-4,-1]]){if(!s.rights.includes(right)||b[rf]!==rook)continue;let clear=true;for(let j=home+step;j!==rf;j+=step)if(b[j])clear=false;if(clear&&!attacked(s,home+step,opposite(c))&&!attacked(s,home+2*step,opposite(c)))add(f,home+2*step,{castle:true});}}}
 }return out;
}
export function apply(s,m){let b=s.board.slice(),p=b[m.from],capture=b[m.to],rights=s.rights; b[m.from]=null;b[m.to]=m.promotion?(s.turn==='w'?m.promotion.toUpperCase():m.promotion):p;
 if(m.ep){let j=m.to+(s.turn==='w'?8:-8);capture=b[j];b[j]=null;}
 if(m.castle){let rf=m.to>m.from?m.from+3:m.from-4,rt=m.to>m.from?m.from+1:m.from-1;b[rt]=b[rf];b[rf]=null;}
 if(p==='K')rights=rights.replace(/[KQ]/g,'');if(p==='k')rights=rights.replace(/[kq]/g,'');
 for(let [i,ch] of [[0,'q'],[7,'k'],[56,'Q'],[63,'K']])if(m.from===i||m.to===i)rights=rights.replace(ch,'');
 return {board:b,turn:opposite(s.turn),rights,ep:p.toLowerCase()==='p'&&Math.abs(m.to-m.from)===16?(m.to+m.from)/2:-1,half:p.toLowerCase()==='p'||capture?0:s.half+1,full:s.full+(s.turn==='b'?1:0)};
}
export function legal(s){return pseudo(s).filter(m=>!check(apply(s,m),s.turn));}
export function key(s){let ep=s.ep>=0&&legal(s).some(m=>m.ep)?s.ep:'-';return s.board.map(p=>p||'.').join('')+' '+s.turn+' '+s.rights+' '+ep;}
export function insufficient(s){let pieces=s.board.map((p,i)=>({p,i})).filter(x=>x.p&&x.p.toLowerCase()!=='k');if(!pieces.length)return true;if(pieces.length===1&&'bn'.includes(pieces[0].p.toLowerCase()))return true;if(pieces.every(x=>x.p.toLowerCase()==='b'))return new Set(pieces.map(x=>((x.i>>3)+x.i%8)%2)).size===1;return false;}
export function status(s,keys=[]){let moves=legal(s);if(!moves.length)return check(s)?{over:true,result:'Checkmate',winner:opposite(s.turn)}:{over:true,result:'Stalemate'};if(insufficient(s))return {over:true,result:'Insufficient material'};if(s.half>=150)return {over:true,result:'75-move rule'};let k=key(s);if(keys.filter(x=>x===k).length>=5)return {over:true,result:'Fivefold repetition'};return {over:false,check:check(s),claim:s.half>=100||keys.filter(x=>x===k).length>=3};}
export function notation(s,m){let p=s.board[m.from],t=p.toUpperCase(),capture=!!s.board[m.to]||m.ep;if(m.castle)return m.to>m.from?'O-O':'O-O-O';let prefix=t==='P'?(capture?square(m.from)[0]:''):t; if(t!=='P'){let others=legal(s).filter(x=>x.to===m.to&&x.from!==m.from&&s.board[x.from]===p);if(others.length)prefix+=others.every(x=>x.from%8!==m.from%8)?square(m.from)[0]:others.every(x=>(x.from>>3)!==(m.from>>3))?square(m.from)[1]:square(m.from);}
 let n=prefix+(capture?'x':'')+square(m.to)+(m.promotion?'='+m.promotion.toUpperCase():'');let next=apply(s,m);if(check(next))n+=legal(next).length?'+':'#';return n;}
