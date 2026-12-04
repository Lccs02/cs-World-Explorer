import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { formatValue, matchesCountry, safeNotes, segments, valueAt, type Atlas } from '../src/model.ts';
import { dailyExhibit, exhibits } from '../src/exhibits.ts';

const atlas:Atlas=JSON.parse(readFileSync(new URL('../public/data/atlas.json',import.meta.url),'utf8'));
test('国家搜索接受中文、英文和两种 ISO 代码',()=>{
  const china=atlas.countries.find(c=>c.id==='CHN')!;
  for(const term of ['中国','China','CHN','cn']) assert.ok(matchesCountry(china,term));
  assert.ok(!matchesCountry(china,'日本'));
});
test('数值 0 与空值分别展示，且人均单位明确',()=>{
  assert.equal(formatValue(null,'urban'),'暂无数据');assert.equal(formatValue(0,'urban'),'0%');
  assert.equal(formatValue(15000,'gdpPerCapita'),'1.5万美元/人');
  assert.equal(valueAt(undefined,'gdp',0),null);
});
test('图线保留逐段缺失和孤立点',()=>{
  assert.deepEqual(segments([null,3,4,null,0,null]),[[[1,3],[2,4]],[[4,0]]]);
});
test('手记能回读，损坏的记录会阻止覆盖',()=>{
  const n={id:'a',title:'街角',body:'原始观察',date:'2026-12-03',source:'街区'};
  assert.deepEqual(safeNotes(JSON.stringify([n])),[n]);assert.deepEqual(safeNotes(null),[]);
  assert.throws(()=>safeNotes('[{"title":"x"}]'));
});
test('每展均有可回溯的时间线、来源和观察任务',()=>{
  assert.equal(new Set(exhibits.map(e=>e.id)).size,exhibits.length);
  for(const e of exhibits){
    const ids=new Set(e.sources.map(s=>s.id));assert.ok(atlas.countries.some(c=>c.id===e.countryCode));
    assert.deepEqual(new Set(e.sections.map(s=>s.kind)),new Set(['事实','理论','观点']));
    for(const s of [...e.sections,...e.timeline])for(const id of s.sourceIds)assert.ok(ids.has(id));
    assert.ok(e.sources.every(s=>s.url.startsWith('https://'))&&e.fieldwork.question);
  }
});
test('每日主题按本地日历轮换',()=>{
  const days=Array.from({length:exhibits.length},(_,i)=>dailyExhibit(new Date(2026,11,3+i)).id);
  assert.equal(new Set(days).size,exhibits.length);
  assert.equal(days[0],dailyExhibit(new Date(2026,11,3,23,59)).id);
});
