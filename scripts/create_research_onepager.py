#!/usr/bin/env python3
from pathlib import Path
import csv,json
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/research-confirmation-20261228'
def main():
 s=json.loads((OUT/'summary.json').read_text());chance=s['chance']
 pdfmetrics.registerFont(TTFont('DejaVu','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
 pdfmetrics.registerFont(TTFont('DejaVuBold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
 styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='BodyBrief',fontName='DejaVu',fontSize=9,leading=13,textColor=colors.HexColor('#24354a'),spaceAfter=7));styles.add(ParagraphStyle(name='BriefHeading',fontName='DejaVuBold',fontSize=10.5,leading=14,textColor=colors.HexColor('#087aca'),spaceBefore=10,spaceAfter=5));styles.add(ParagraphStyle(name='TinyBrief',fontName='DejaVu',fontSize=7.6,leading=10.8,textColor=colors.HexColor('#526579')))
 body=styles['BodyBrief'];heading=styles['BriefHeading'];tiny=styles['TinyBrief'];flow=[]
 def p(t,style=body):return Paragraph(t,style)
 flow +=[p('BACKTESTS / RESEARCH PROGRESS',heading),Paragraph('Finding a repeatable trading edge',ParagraphStyle('TitleBrief',fontName='DejaVuBold',fontSize=22,leading=27,textColor=colors.HexColor('#18212c'),spaceAfter=8)),p('Historical study through 24 December 2026 | 500 stocks | Fixed rules | No validated edge yet',tiny),Spacer(1,10)]
 flow +=[p('What are we trying to do?',heading),p('Identify individual stocks where a simple trading rule produces durable net expectancy after realistic costs and capital limits. Separate repeatable evidence from lucky winners, without tuning parameters to improve the historical result. The product displays stock-wise results; the backend performs the calculations.')]
 flow +=[p('What have we built and tested?',heading)]
 done=[['Foundation','Daily + native 5-minute collection, flagged datasets, delivery/intraday engines, durable jobs and results site.'],['Trend study','Frozen 20/50 SMA rule: common-coverage baseline, market gate, sector proxy and both gates; all 500 stocks.'],['Selection + MR','Annual earlier-only PF>1 / 20-trade admission; actual policy resimulation. One fixed RSI(2) pullback rule, not a parameter search.'],['Confirmation','5,000 campaign chance comparisons; CENTRAL/HEAVY execution stress; 20 actual shared-capital cases.']]
 table=Table([[p(a,tiny),p(b,tiny)] for a,b in done],colWidths=[92,415]);table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(0,-1),colors.HexColor('#edf4fb')),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#d8e1ec')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));flow.append(table)
 flow +=[p('What did the latest evidence show?',heading),p('All three descriptive mean-reversion candidates fail the heavier independent execution-cost stress. Earlier selection used only prior trades, but later results remain unstable. Shared cash changes which signals can be filled.')]
 candidates=list(csv.DictReader((OUT/'prior_candidate_followthrough.csv').open()));data=[['Stock','CENTRAL PF / n','HEAVY PF / n','Shared CENTRAL PF / n']]
 for r in candidates:data.append([r['symbol'],f"{float(r['central_PF']):.2f} / {r['central_trades']}",f"{float(r['heavy_PF']):.2f} / {r['heavy_trades']}",f"{float(r['shared_central_PF']):.2f} / {r['shared_central_trades']}"])
 t=Table(data,colWidths=[110,115,115,167]);t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'DejaVu'),('FONTNAME',(0,0),(-1,0),'DejaVuBold'),('FONTSIZE',(0,0),(-1,-1),8),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#edf4fb')),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#d8e1ec'))]));flow.append(t)
 flow +=[Spacer(1,6),p(f"Conditional Holm rejections: {chance['holm_rejections']} / 5,000. No selected-policy stock survives HEAVY PF>1 with 20+ trades. The shared RSI account ends at ₹38,239 from ₹1,00,000 under CENTRAL/alphabetical priority; this is not a pooled stock-selection PF.",tiny)]
 flow +=[p('What remains uncertain?',heading),p('Source/action/calendar continuity, current-universe survivorship, retrospective sector and adjusted-price history, dividends, execution assumptions and unresolved claims remain flagged. Chance tests condition on saved closed trades; selection is not refitted in the bootstrap. This is not fresh OOS or calibrated post-selection proof. Locked marks are not realizable-value bounds.',tiny)]
 flow +=[p('What do we do next?',heading),p('<b>One research milestone remains: prospective shadow observation (inactive).</b> Freeze the paper protocol, untouched future dates, costs, admission and failure criteria before observation. Do not promote these historical candidates or retune to erase losses. Product milestones: 0 remaining. Collection: 0/4 remaining (0% by milestone count, not data cleanliness).',body)]
 def footer(c,doc):
  c.setStrokeColor(colors.HexColor('#d8e1ec'));c.line(44,39,A4[0]-44,39);c.setFont('DejaVu',7);c.setFillColor(colors.HexColor('#526579'));c.drawString(44,26,'Backtests | Research confirmation | No live orders or prospective activation');c.drawRightString(A4[0]-44,26,'1 / 1')
 path=OUT/'one-page-report.pdf';doc=SimpleDocTemplate(str(path),pagesize=A4,rightMargin=44,leftMargin=44,topMargin=32,bottomMargin=46,title='Backtests - research purpose, progress and next step',author='Backtests research workspace');doc.build(flow,onFirstPage=footer,onLaterPages=footer)
 reader=PdfReader(str(path));assert len(reader.pages)==1, len(reader.pages)
 print('Created one-page PDF:',path)
if __name__=='__main__':main()
