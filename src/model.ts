export type Metric = 'gdp' | 'population' | 'gdpPerCapita' | 'urban' | 'life' | 'industry' | 'research';
export type Country = { id: string; iso2: string; name: string; region: string; series: Partial<Record<Metric,(number|null)[]>> };
export type Atlas = { years: number[]; countries: Country[]; indicators: Partial<Record<Metric,{name:string;unit:string;code:string;url:string}>>; sourceUpdated: string };
export type MapData = {width:number;height:number;graticule:string;outline:string;features:{id:string;name:string;path:string;center:[number,number]}[]};
export type Note = {id:string;title:string;body:string;date:string;source:string};
export const metrics: Record<Metric,string> = {gdp:'GDP 总量',population:'人口总量',gdpPerCapita:'人均 GDP',urban:'城镇人口占比',life:'预期寿命',industry:'工业增加值占比',research:'研发支出占比'};
const englishNames = new Intl.DisplayNames(['en'],{type:'region'});
const names = new Intl.DisplayNames(['zh-Hans'],{type:'region'});
export function countryName(c:Country) {
  if (!/^[A-Z]{2}$/.test(c.iso2)) return c.name;
  const localized = names.of(c.iso2);
  return localized && localized !== c.iso2 ? localized : c.name;
}
export function valueAt(c:Country|undefined,m:Metric,index:number) {return c?.series[m]?.[index] ?? null;}
export function unitFor(m:Metric) {
  if (m==='gdpPerCapita') return '现价美元/人';
  if (m==='gdp') return '现价美元';
  if (m==='population') return '人';
  if (m==='life') return '年';
  return '%';
}
export function formatValue(value:number|null,m:Metric) {
  if (value===null || !Number.isFinite(value)) return '暂无数据';
  const unit = m==='gdp'?'美元':m==='gdpPerCapita'?'美元/人':unitFor(m);
  let divisor=1, scale='';
  if (Math.abs(value)>=1e12) {divisor=1e12;scale='万亿';}
  else if (Math.abs(value)>=1e8) {divisor=1e8;scale='亿';}
  else if (Math.abs(value)>=1e4) {divisor=1e4;scale='万';}
  return (value/divisor).toLocaleString('zh-CN',{maximumFractionDigits:2})+scale+unit;
}
export function matchesCountry(c:Country,q:string) {
  const english=/^[A-Z]{2}$/.test(c.iso2)?englishNames.of(c.iso2):'';
  return (countryName(c)+' '+c.name+' '+english+' '+c.id+' '+c.iso2).toLowerCase().includes(q.trim().toLowerCase());
}
export function safeNotes(raw:string|null):Note[] {
  if (!raw) return [];
  const val:unknown=JSON.parse(raw);
  if (!Array.isArray(val) || !val.every(n=>n && ['id','title','body','date','source'].every(k=>typeof n[k]==='string'))) throw Error('invalid notebook');
  return val as Note[];
}
export function segments(values:(number|null)[]) {
  const result:[number,number][][]=[]; let line:[number,number][]=[];
  values.forEach((v,i)=>{if(v!==null && Number.isFinite(v)){line.push([i,v]);}else if(line.length){result.push(line);line=[];}});
  if(line.length)result.push(line);return result;
}
export function route():{page:string;id:string;params:URLSearchParams} {
  const [path,query='']=window.location.hash.replace(/^#\/?/,'').split('?');
  const [page='home',id='']=path.split('/');
  return {page:page||'home',id,params:new URLSearchParams(query)};
}
