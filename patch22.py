#!/usr/bin/env python3
"""v2.2 식재료 도감 패치 — yoriking.html(빌드본)에 직접 적용"""
import sys, re
P = sys.argv[1] if len(sys.argv) > 1 else 'yoriking.html'
s = open(P, encoding='utf-8').read()
assert 'DEX_G' not in s, 'already patched'

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n >= 1, ('not found', old[:80])
    if count == 1:
        assert n == 1, ('not unique', n, old[:80])
    s = s.replace(old, new)

# 1) 버전
rep("식생활 단원 반영 v2.1'", "식생활 단원 반영 v2.2'")

# 2) 저장 구조
rep("function defaultSave(){ return {stage:0,", "function defaultSave(){ return {dex:{},stage:0,")

# 3) 재료 꺼내기 성공 → 도감에 기록
rep("if(!wrong.length&&!miss.length){ const st=m.st; closeMG();",
    "if(!wrong.length&&!miss.length){ const st=m.st; closeMG(); dexAdd(st.items);")

# 4) 도감 본체 (도전 과제 목록 바로 뒤)
DEX_JS = r"""
/* ===================== 식재료 도감 (v2.2) ===================== */
/* 식품군: 5학년 식품 구성 자전거 기준 — RECIPE_FG(손님 자전거 계산)와 같은 분류. 식초·소금은 양념 */
const DEX_G={sweetpotato:'grain',potato:'grain',rice:'grain',tortilla:'grain',
  egg:'protein',beef:'protein',anchovy:'protein',crab:'protein',ham:'protein',
  kimchi:'veg',perilla:'veg',carrot:'veg',danmuji:'veg',lettuce:'veg',cucumber:'veg',redpepper:'veg',greenonion:'veg',zucchini:'veg',mushroom:'veg',laver:'veg',kelp:'veg',
  cheese:'milk',sesame:'fat',sugar:'fat',vinegar:'sauce',salt:'sauce'};
const DEX_GRP=[['grain','곡류','#e8c070'],['protein','고기·생선·달걀·콩류','#ff6a7a'],['veg','채소류','#5ac85a'],['milk','우유·유제품류','#7ac8ff'],['fat','유지·당류','#c89ae0'],['sauce','양념','#c8b8a8']];
const DEX_GNOTE={fat:'유지·당류는 적게 먹는 식품군이에요.',sauce:'음식의 맛을 내는 양념이에요.'};
const DEX=(()=>{ const seen=[]; CONTENT.recipes.forEach(r=>r.steps.forEach(st=>{ if(st.t==='pick') st.items.forEach(k=>{ if(!seen.includes(k)&&CONTENT.ingredients[k]) seen.push(k); }); }));
  const go=g=>DEX_GRP.findIndex(x=>x[0]===g); return seen.sort((a,b)=>go(DEX_G[a]||'sauce')-go(DEX_G[b]||'sauce')); })();
const dexGrp=k=>DEX_GRP.find(x=>x[0]===(DEX_G[k]||'sauce'));
const dexHas=k=>!!(S&&S.dex&&S.dex[k]);
const dexCount=()=>DEX.filter(dexHas).length;
function dexAdd(items){
  if(!S||!items) return; S.dex=S.dex||{}; const fresh=[];
  items.forEach(k=>{ if(!DEX.includes(k)) return; const e=S.dex[k]; if(e) e.n=(e.n||0)+1; else { S.dex[k]={n:1,d:S.day}; fresh.push(k); } });
  if(!fresh.length||!R) return; R.dexToday=(R.dexToday||[]).concat(fresh);
  const names=fresh.map(k=>CONTENT.ingredients[k].n);
  setTimeout(()=>toast(`📖 도감에 새 식재료! ${names.join(', ')} (${dexCount()}/${DEX.length})`,'good'),500);
  DEX_GRP.forEach(g=>{ const all=DEX.filter(k=>DEX_G[k]===g[0]); if(all.length&&fresh.some(k=>DEX_G[k]===g[0])&&all.every(dexHas)) setTimeout(()=>toast(`📖 「${g[1]}」 재료를 모두 모았어요!`,'good'),1600); });
}
const DEXSIL={};
function dexSil(k){ if(DEXSIL[k]) return DEXSIL[k]; const src=IC[k], c=document.createElement('canvas'); c.width=src.width; c.height=src.height; const x=c.getContext('2d'); x.drawImage(src,0,0);
  const d=x.getImageData(0,0,c.width,c.height); for(let i=0;i<d.data.length;i+=4){ if(d.data[i+3]>10){ d.data[i]=0x8a; d.data[i+1]=0x7a; d.data[i+2]=0xa0; d.data[i+3]=255; } } x.putImageData(d,0,0); return DEXSIL[k]=c; }
const dexUses=k=>CONTENT.recipes.filter(r=>r.steps.some(st=>st.t==='pick'&&st.items.includes(k)));
let dexSel=null;
function dexBody(){
  if(!dexSel||!DEX.includes(dexSel)) dexSel=DEX.find(dexHas)||DEX[0];
  const cards=DEX.map(k=>{ const on=dexHas(k), g=dexGrp(k);
    return `<button class="dxc ${on?'on':''} ${k===dexSel?'sel':''}" data-dx="${k}" style="${on?'border-bottom-color:'+g[2]:''}"><img src="${on?spriteURL(IC[k],3,'dx'+k):spriteURL(dexSil(k),3,'dxs'+k)}"><span>${on?CONTENT.ingredients[k].n:'?'}</span></button>`; }).join('');
  const grp=DEX_GRP.map(g=>{ const all=DEX.filter(k=>DEX_G[k]===g[0]), n=all.filter(dexHas).length; return `<i class="dxg ${n===all.length?'full':''}" style="background:${n?g[2]:'#eee'}">${g[1]} ${n}/${all.length}</i>`; }).join('');
  return `<div class="dxHead"><b>📖 모은 식재료 ${dexCount()} / ${DEX.length}</b><span class="dxGrp">${grp}</span></div>
    <div class="dxWrap"><div class="dxGrid">${cards}</div><div class="dxDet">${dexDetail(dexSel)}</div></div>`;
}
function dexDetail(k){
  const ing=CONTENT.ingredients[k], g=dexGrp(k), uses=dexUses(k);
  if(!dexHas(k)){ const r=uses.find(r=>S.unlocked.includes(r.id))||uses[0];
    return `<img class="dxBig" src="${spriteURL(dexSil(k),6,'dxS'+k)}"><div class="dxNm">???</div><div class="dxTxt">아직 못 모았어요.<br><b>「${r.name}」</b>${josa(r.name,'을','를')} 만들 때 재료를 꺼내면 도감에 들어와요.${S.unlocked.includes(r.id)?'':'<br>(상점에서 레시피를 먼저 배워요)'}</div>`; }
  const rule=ing.sel&&CONTENT.selectRules[ing.sel];
  const prep=[]; CONTENT.recipes.forEach(r=>r.steps.forEach(st=>{ if(st.ing===k&&st.t!=='pick') prep.push(`${r.short}: ${st.l}`); }));
  const e=S.dex[k];
  return `<img class="dxBig" src="${spriteURL(IC[k],6,'dxB'+k)}"><div class="dxNm">${ing.n}</div>
    <div><i class="dxg" style="background:${g[2]}">${g[1]}</i></div>${DEX_GNOTE[g[0]]?`<div class="dxTxt dim">${DEX_GNOTE[g[0]]}</div>`:''}
    ${rule?`<div class="dxTxt"><b>고르는 방법</b><br>${rule.learn}</div>`:''}
    ${prep.length?`<div class="dxTxt"><b>손질하기</b><br>${prep.slice(0,3).join('<br>')}</div>`:''}
    <div class="dxTxt"><b>들어가는 요리</b><div class="dxUse">${uses.map(r=>`<img title="${r.name}" class="${S.unlocked.includes(r.id)?'':'lk'}" src="${spriteURL(IC[r.id],2,'mm'+r.id)}">`).join('')}</div></div>
    <div class="dxTxt dim">${e.d}일차에 처음 모음 · ${e.n}번 꺼내 씀</div>`;
}
function dexBind(){ document.querySelectorAll('[data-dx]').forEach(b=>b.onclick=()=>{ dexSel=b.dataset.dx; SFX.tap(); shop('dex'); }); }
function dexTodayBox(){ const t=(R&&R.dexToday)||[]; if(!t.length) return '';
  return `<div class="learn" style="background:#fff4e0"><b>📖 오늘 새로 모은 식재료</b> (${dexCount()}/${DEX.length})<div class="dxToday">${t.map(k=>`<span><img src="${spriteURL(IC[k],2,'dxt'+k)}">${CONTENT.ingredients[k].n}</span>`).join('')}</div></div>`; }
ACH.push({id:'dx13',n:'재료 탐험가',d:'식재료 도감 절반 채우기',r:2000,v:()=>dexCount(),g:Math.ceil(DEX.length/2)},
         {id:'dxAll',n:'식재료 박사',d:'식재료 도감 모두 채우기',r:6000,v:()=>dexCount(),g:DEX.length});
"""
rep("const achCount=()=>", DEX_JS + "const achCount=()=>")

# 5) 상점 탭 + 본문 + 바인딩
rep("""<button class="tab ${tab==='note'?'on':''}" data-t="note">실과 노트</button></div>`;""",
    """<button class="tab ${tab==='note'?'on':''}" data-t="note">실과 노트</button><button class="tab ${tab==='dex'?'on':''}" data-t="dex">📖 식재료 도감</button></div>`;""")
rep("  else { const L=ALL_TIPS.filter(", "  else if(tab==='dex') body=dexBody();\n  else { const L=ALL_TIPS.filter(")
rep("  $('#bBackS').onclick=prepScreen;\n}", "  $('#bBackS').onclick=prepScreen; if(tab==='dex') dexBind();\n}")

# 6) 준비 화면 버튼
rep("""<button class="pbtn small" id="pNote">실과 노트</button>""",
    """<div class="pRow"><button class="pbtn small" id="pNote">실과 노트</button><button class="pbtn small" id="pDex">📖 도감 ${dexCount()}/${DEX.length}</button></div>""")
rep("$('#pNote').onclick=()=>shop('note');", "$('#pNote').onclick=()=>shop('note'); $('#pDex').onclick=()=>shop('dex');")

# 7) 하루 정산
rep("""<div class="learn" style="background:#f0ffe8"><b>가게 등급: ${STAGES[S.stage].n}</b>""",
    """${dexTodayBox()}<div class="learn" style="background:#f0ffe8"><b>가게 등급: ${STAGES[S.stage].n}</b>""")

# 8) 게임 방법
rep("""★ <b>2인분 조리</b> (2일차부터)""",
    """★ <b>식재료 도감</b>: 요리할 때 꺼낸 재료가 도감에 모여요. 준비 화면 「📖 도감」에서 식품군·고르는 방법·손질 방법을 확인해요!<br>
    ★ <b>2인분 조리</b> (2일차부터)""")

# 9) CSS
CSS = """
.dxHead{display:flex;align-items:center;gap:10px;margin-bottom:6px;flex-wrap:wrap}.dxGrp{display:flex;gap:4px;flex-wrap:wrap}
.pRow{display:flex;gap:6px}.pRow .pbtn{flex:1;padding-left:4px;padding-right:4px}
.dxg{font-family:'Galmuri',sans-serif;font-style:normal;font-size:12px;padding:1px 6px;border:2px solid #3a2430;color:#3a2430;display:inline-block}.dxg.full{box-shadow:inset 0 -3px 0 rgba(0,0,0,.18)}
.dxWrap{display:flex;gap:10px;align-items:flex-start}
.dxGrid{display:grid;grid-template-columns:repeat(6,72px);gap:5px}
.dxc{background:#f1edf3;border:3px solid #b8b0c0;border-bottom-width:6px;padding:4px 2px;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:12px;color:#8a7a92;height:78px}
.dxc img{width:36px;height:36px;image-rendering:pixelated}.dxc.on{background:#fff;border-color:#3a2430;color:#3a2430}
.dxc.sel{outline:4px solid #ff6fae;outline-offset:-1px}
.dxDet{flex:1;background:#fffbe8;border:3px solid #3a2430;padding:10px;min-height:400px;text-align:center}
.dxBig{width:72px;height:72px;image-rendering:pixelated}.dxNm{font-size:22px;margin:2px 0 4px;font-family:'Galmuri',sans-serif}
.dxTxt{text-align:left;margin-top:8px;font-size:14px;line-height:1.5}.dxTxt.dim{color:#7a6a80;font-size:14px}
.learn .dim{font-family:'Galmuri',sans-serif}
.dxUse{display:flex;gap:4px;flex-wrap:wrap;margin-top:2px}.dxUse img{width:32px;image-rendering:pixelated;background:#fff;border:2px solid #3a2430}.dxUse img.lk{opacity:.35}
.dxToday{display:flex;gap:10px;flex-wrap:wrap;margin-top:4px}.dxToday span{display:flex;align-items:center;gap:3px}.dxToday img{width:24px;image-rendering:pixelated}
"""
rep(".items{display:grid;grid-template-columns:1fr 1fr;gap:6px}", CSS.strip() + "\n.items{display:grid;grid-template-columns:1fr 1fr;gap:6px}")

open(P, 'w', encoding='utf-8').write(s)
print('patched', len(s))
