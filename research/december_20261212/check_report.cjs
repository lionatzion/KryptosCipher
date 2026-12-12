// Test the report's embedded program and event handlers with a small DOM
// substitute. No browser installation or network required. Does not test CSS.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
process.chdir(__dirname);
const html=fs.readFileSync('Kryptos-K4-2026-12-12.html','utf8');
const gold=JSON.parse(fs.readFileSync('results/next_letter.json'));
const canon=JSON.parse(fs.readFileSync('inputs/data.json'));
class Element {
 constructor(props={}) {
  this.dataset=props;
  this.attrs={};
  this.events={};
  this.classList={toggle:(c,v)=>{this[c]=v}};
 }
 querySelector(s){assert.equal(s,'span');return this.span??=(new Element());}
 addEventListener(t,fn){this.events[t]=fn;}
 setAttribute(k,v){this.attrs[k]=v;}
 click(){this.events.click({target:this});}
}
const ids=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],new Element()]));
const buttons=[...html.matchAll(/<button ([^>]+)>(.*?)<\/button>/g)];
let choices=[],quick=[],cells=[],all=[],locked=0;
for(const [,tag,inner] of buttons){
 const [,name,val]=tag.match(/data-(pos|go|letter)="([^"]+)"/);
 const el=new Element({[name]:val});
 if(name==='pos'){
   all.push(inner);
   if(tag.includes('disabled'))locked++;
   else cells.push(el);
 }else if(name==='go')quick.push(el);
 else choices.push(el);
}
assert.equal(all.join(''),canon.cipher);assert.equal(locked,24);
assert.equal(cells.length,73);assert.equal(choices.length,26);
assert.equal([...html.matchAll(/<option /g)].length,73);
const document={getElementById:id=>ids.get(id),querySelectorAll:sel=>({
 '.choice':choices, '.cell:enabled':cells, '[data-go]':quick
})[sel]};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document});
let checked=0;
for(const b of cells){
 b.click();const n=Number(b.dataset.pos);assert.equal(Number(ids.get('position').value),n);
 const ref=gold.positions.find(x=>x.position===n);
 for(const el of choices){
   el.click();const l=el.dataset.letter;
   const ok=gold.primers.filter(seed=>gold.allowed[seed][n-1].includes(l));
   assert.equal(el.span.textContent,String(ref.counts[gold.letters.indexOf(l)]));
   assert.equal(ids.get('keys').textContent,ok.join('  ·  '));
   assert.equal(el.none,ok.length===0);
   assert.equal(ids.get('readout').textContent.includes('ruled out'),ok.length===0);
   checked++;
 }
}
for(const b of quick){b.click();assert.equal(ids.get('position').value,b.dataset.go)}
ids.get('position').events.change({target:{value:'86'}});
assert.equal(ids.get('position').value,'86');
assert.equal(checked,1898);
console.log('Passed 1,898 lookups, 97 ciphertext letters, 24 fixed positions, three shortcuts and selector.');
