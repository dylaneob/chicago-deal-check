// Pulls the calculator functions out of the built page and runs them on the bundled data (no DOM needed).
const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const L=html.split('\n');const pick=n=>L.find(l=>l.startsWith('function '+n+'('));
const i=L.findIndex(l=>l.startsWith('function calc(')),j=L.findIndex(l=>l.startsWith('function render('));
const DEFm=html.match(/const DEF=(\{.*?\});?\n/s)||html.match(/DEF=(\{.*\})/);
const data=html.match(/<script[^>]*id="data"[^>]*>([\s\S]*?)<\/script>/)[1];
const src=`const B=JSON.parse(${JSON.stringify(data)});const DEF=${process.argv[3]||'null'}||JSON.parse(${JSON.stringify(DEFm?DEFm[1]:'null')});let S={},rentEd={},beds={};`+
 ['cell','defaults','rentFor','rents','pmt','worth','insOf'].map(pick).join('\n')+'\n'+L.slice(i,j).join('\n')+
 `;const out={};S=defaults();let x=calc();out.sample={arv:x.arv,allIn:Math.round(x.allIn),keep:Math.round(x.keep),cash:Math.round(x.cash),vc:Math.round(x.vc),tax:Math.round(x.tax),ins:x.ins};
 const p=DEF.presets[0];S=Object.assign(defaults(),p.S);beds=Object.assign({},p.beds||{});x=calc();out.preset={arvAuto:x.arvAuto,arv:x.arv,allIn:Math.round(x.allIn),keep:Math.round(x.keep),cash:Math.round(x.cash),vc:Math.round(x.vc),ins:x.ins};
 S.arvo='';x=calc();out.preset_auto={arv:x.arv,allIn:Math.round(x.allIn),keep:Math.round(x.keep),cash:Math.round(x.cash),vc:Math.round(x.vc)};return out`;
console.log(JSON.stringify(new Function(src)()));
