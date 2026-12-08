import {readFileSync,readdirSync,mkdirSync,writeFileSync} from 'node:fs';
import {join,relative,resolve} from 'node:path';

const root=resolve(import.meta.dirname,'..'),dist=join(root,'dist');
function files(dir){return readdirSync(dir,{withFileTypes:true}).flatMap(d=>{
  const path=join(dir,d.name);if(d.name==='server'||d.name==='.openai')return [];
  return d.isDirectory()?files(path):[path];
});}
const assets=Object.fromEntries(files(dist).map(p=>[relative(dist,p).replaceAll('\\','/'),readFileSync(p).toString('base64')]));
const sources=JSON.parse(readFileSync(join(dist,'intel.json'),'utf8')).sources;
const ids=Object.fromEntries(sources.filter(s=>s.active).map(s=>[s.id,s.url]));
const code=readFileSync(join(root,'worker/index.js'),'utf8')+`\nconst SOURCE_URLS=${JSON.stringify(ids)};\nconst ASSETS=${JSON.stringify(assets)};\n`;
mkdirSync(join(dist,'server'),{recursive:true});
writeFileSync(join(dist,'server/index.js'),code);
console.log(`Built Worker with ${Object.keys(assets).length} assets and ${Object.keys(ids).length} source IDs (${code.length} bytes)`);
