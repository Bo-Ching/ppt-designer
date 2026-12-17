module.exports=function(ppt,t,p,W,H){
const m=t.margin,g=t.gap,cw=W-2*m,top=1.12,bottom=H-.55,ch=bottom-top;
function text(s,v,x,y,w,h,o={}){if(typeof v!=='string'&&typeof v!=='number')throw Error('Expected text');s.addText(String(v),{x,y,w,h,fontFace:t.font,fontSize:t.bodySize,color:t.primary,margin:0,breakLine:false,valign:'mid',...o,objectName:o.objectName||'pptx:text'});}
function rect(s,x,y,w,h,fill=t.panel,stroke=fill){s.addShape(ppt.ShapeType.rect,{x,y,w,h,fill:{color:fill},line:{color:stroke,width:0.6}});}
function card(s,c,x,y,w,h){rect(s,x,y,w,h,c.fill||t.panel);text(s,c.title||'',x+.18,y+.12,w-.36,.42,{fontSize:t.sectionSize,bold:true,color:t.accent});text(s,Array.isArray(c.body)?c.body.join('\n'):c.body||'',x+.18,y+.64,w-.36,h-.8,{valign:'top',fontSize:c.fontSize||t.bodySize,breakLine:false});}
function code(s,c,x,y,w,h){rect(s,x,y,w,h,t.code);text(s,c.title||'Code',x+.16,y+.1,w-.32,.35,{color:'FFFFFF',bold:true,fontSize:15});const lines=(c.code||'').split('\n'), lh=Math.min(.28,(h-.65)/lines.length);if(lh<.17)throw Error('Code too dense');lines.forEach((v,i)=>text(s,v,x+.16,y+.55+i*lh,w-.32,lh,{fontFace:t.codeFont,fontSize:c.fontSize||12,color:(c.highlight||[]).includes(i+1)?t.highlight:'FFFFFF'}));}
function arrow(s,x1,y1,x2,y2){s.addShape(ppt.ShapeType.line,{x:x1,y:y1,w:x2-x1,h:y2-y1,line:{color:t.muted,width:1.5,beginArrowType:undefined,endArrowType:'triangle'}});}
function header(s,d,i){rect(s,m,.25,.06,.57,t.accent);text(s,d.title||p.title,m+.16,.22,cw-.16,.55,{fontSize:t.titleSize,bold:true});if(d.subtitle)text(s,d.subtitle,m+.16,.77,cw-.16,.25,{fontSize:12,color:t.muted});rect(s,m,1.05,cw,.012,t.border);text(s,String(i+1),W-m-.4,H-.35,.4,.2,{fontSize:10,color:t.muted,align:'right'});if(d.sources?.length)text(s,d.sources.join(' | '),m,H-.42,cw-.55,.32,{fontSize:9,color:t.muted});}

function chart(s,c,x,y,w,h){
 s.addChart(ppt.ChartType[c.type||'bar'],c.series,{x,y,w,h,showLegend:true,showTitle:false,chartColors:[t.accent,t.muted,t.positive],showValue:true,catAxisLabelFontFace:t.font,valAxisLabelFontFace:t.font,legendFontFace:t.font,dataLabelFormatCode:'0.##',dataLabelColor:t.primary,dataLabelFormatCode:'0.##',...c.options});
}
function renderComponent(s,c){
 const r=c.region,g=t.gap,dx=(cw-11*g)/12,dy=(ch-11*g)/12;
 const {x,y,w,h}=c.box||{x:m+r.col*(dx+g),y:top+r.row*(dy+g),w:r.colSpan*(dx+g)-g,h:r.rowSpan*(dy+g)-g};
 switch(c.type){
 case 'card':return card(s,c,x,y,w,h);
 case 'code-block':return code(s,c,x,y,w,h);
 case 'text':return text(s,c.text,x,y,w,h,{valign:'top'});
 case 'bullet-list':
  text(s,c.title,x,y,w,.42,{fontSize:t.sectionSize,bold:true,color:t.accent});
  return text(s,c.items.map(v=>'• '+v).join('\n'),x,y+.5,w,h-.5,{valign:'top'});
 case 'kpi':
  rect(s,x,y,w,h,t.panel);
  text(s,c.label,x+.15,y+.12,w-.3,.4,{fontSize:16,color:t.muted});
  text(s,c.value,x+.15,y+.58,w-.3,.65,{fontSize:32,bold:true,color:t.accent});
  if(c.detail)text(s,c.detail,x+.15,y+1.32,w-.3,h-1.42,{fontSize:14,valign:'top'});
  return;
 case 'process-flow': {
  const gap=.35,ww=(w-gap*(c.steps.length-1))/c.steps.length,hh=Math.min(h,1.15),yy=y+(h-hh)/2;
  c.steps.forEach((v,i)=>{const xx=x+i*(ww+gap);rect(s,xx,yy,ww,hh,t.diagram);text(s,v,xx+.10,yy+.08,ww-.2,hh-.16,{align:'center',fontSize:16,bold:true});if(i<c.steps.length-1)arrow(s,xx+ww+.03,yy+hh/2,xx+ww+gap-.03,yy+hh/2);});return;
 }
 case 'table': {
  const rows=[c.headers.map(v=>({text:v,options:{fill:t.accent,color:'FFFFFF',bold:true}})),...c.rows.map((row,i)=>row.map(v=>({text:v,options:{fill:i%2?t.panel:'FFFFFF',color:t.primary}})))];
  return s.addTable(rows,{x,y,w,h,rowH:Math.min(.48,h/rows.length),fontFace:t.font,fontSize:14,border:{type:'solid',pt:.5,color:t.border},margin:.06,autoPage:false});
 }
 case 'chart':return chart(s,c.chart,x,y,w,h);
 default:throw Error('Unknown approved component '+c.type);
 }
}
return {text,rect,card,code,arrow,header,chart,renderComponent,m,g,cw,top,bottom,ch};
};
