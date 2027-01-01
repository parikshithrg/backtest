import fs from 'node:fs/promises';
const folder='/home/parikshith/Documents/Backtests/reports/delivery-trend-research-deck';
function text(slide,value,left,top,width,height,size=27,color='#18263C',bold=false){
 const shape=slide.shapes.add({geometry:'textbox',position:{left,top,width,height},fill:'none',line:{fill:'none',width:0}});
 shape.text=value;shape.text.style={typeface:'Inter',fontSize:size,color,bold};return shape;
}
export async function buildBatch({presentation,input}){
 const specs=JSON.parse(await fs.readFile(folder+'/slides.json','utf8'));
 if(input.start===0){
  if(presentation.slides.items.length===2)presentation.slides.delete(0);
  presentation.resolve('sh/cjm1kva5').text='₹1,00,000 model cash\n₹25,000 per entry including charges\n1 January 2024 to 24 December 2026 (partial)';
  presentation.resolve('sh/cjm1kva5').position={left:80,top:540,width:1100,height:126};
 }
 const selected=specs.slice(input.start,input.end);
 for(const sp of selected){
  const s=presentation.slides.add({width:1280,height:720});s.background.fill='#FAFBFD';
  const n=sp.number;text(s,sp.title,64,42,1152,110,44,'#0B1830',true);
  if(sp.subtitle)text(s,sp.subtitle,66,153,1136,48,25,'#52627A');
  if(sp.kind==='text'){
   const top=174;const step=108;
   sp.body.forEach((p,i)=>text(s,p,68,top+i*step,1120,100,27,'#21334C'));
  }else if(sp.kind==='table'){
   const values=[sp.headers,...sp.rows];const y=sp.subtitle?211:181;const noteHeight=sp.note?94:0;
   const height=Math.min(420,values.length*64);const widths=sp.widths||Array(values[0].length).fill(1136/values[0].length);
   const tb=s.tables.add({rows:values.length,columns:values[0].length,left:66,top:y,width:1136,height,columnWidths:widths,values});
   tb.borders.assign({fill:'#D8E0E8',width:0.6,style:'solid'});
   for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
    const cell=tb.getCell(r,c);cell.fill=r===0?'#0B1830':r%2===1?'#FFFFFF':'#EEF3F7';
    cell.text.style={typeface:'Inter',fontSize:23,bold:r===0,color:r===0?'#FFFFFF':'#18263C'};
   }
  }else if(sp.kind==='chart'){
   s.charts.add(sp.chartType,{position:{left:75,top:sp.subtitle?208:177,width:1125,height:382},categories:sp.categories,series:sp.series,hasLegend:true,legend:{position:'bottom',textStyle:{typeface:'Inter',fontSize:21}},barOptions:{direction:'column',grouping:'clustered',gapWidth:120},xAxis:{textStyle:{typeface:'Inter',fontSize:22}},yAxis:{textStyle:{typeface:'Inter',fontSize:20},numberFormatCode:sp.title.includes('narrower')?'0':'#,##0',majorGridlines:{fill:'#D8E0E8',width:0.6,style:'solid'}},chartFill:'#FAFBFD',plotAreaFill:'#FAFBFD',chartLine:{fill:'none',width:0},dataLabels:{showValue:sp.title.includes('narrower'),position:'outEnd',textStyle:{typeface:'Inter',fontSize:22}},lineOptions:{smooth:false}});
  }
  if(sp.note)text(s,sp.note,68,sp.kind==='text'?616:611,1120,74,22,'#52627A');
  text(s,String(n).padStart(2,'0'),1160,680,56,24,16,'#66778E');
  s.speakerNotes.text=[...sp.source_paths.map(p=>'Source: '+p),'',sp.note||'',...sp.body||[]].join('\n');
 }
 return {added:selected.length,totalSlides:presentation.slides.items.length,range:[input.start,input.end]};
}
