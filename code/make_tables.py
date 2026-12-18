"""Tables of the revised paper (64-district NDVI table, main comparison, year-direction table). python code/make_tables.py OUTDIR"""
import json,sys
import os;O=sys.argv[1];os.makedirs(O,exist_ok=True);N=json.load(open('results/ndvi_slopes_64.json'))['m64'];V=json.load(open('results/incremental_and_history.json'));X=json.load(open('results/nonlinear_and_planted.json'))['models']
m=lambda x,k=3:('$-$' if round(x,k)<0 else '')+f'{abs(x):.{k}f}'
pv=lambda p:'$<$0.001' if p<.001 else f'{p:.3f}'
t=r"""\begin{table*}[t]
\caption{Yield change (t/ha) per standard deviation of MODIS NDVI in all 64 districts, 2016--2024 (standard errors in parentheses). Shared part + district part = slope with district effects.}
\label{tab:mask}\centering\footnotesize\setlength{\tabcolsep}{5.5pt}
\begin{tabular}{llcccccccc}\toprule
& & \multicolumn{4}{c}{District effects} & \multicolumn{2}{c}{District and year effects} & \multicolumn{2}{c}{First difference}\\
Mask & Metric & Slope & $p$ & Shared part & District part & Slope & $p$ & Slope & $p$\\\midrule
"""
for k,l in(('none','No mask'),('cropland','Cropland'),('boro2017','Boro 2017'),('hybrid','Yearly hybrid')):
    for v,vl in(('peak','Peak'),('mean','Mean'),('integ','Integrated')):
        o=N[k][v];c=o['common_share_var']*o['b_common'];r=(1-o['common_share_var'])*o['twfe']['b'];assert abs(c+r-o['fe']['b'])<1e-9
        g=lambda s:f"{m(o[s]['b'])} ({o[s]['se']:.3f}) & {pv(o[s]['p_wild'])}"
        t+=(l if v=='peak' else '')+f" & {vl} & {g('fe')} & {m(c)} & {m(r)} & {g('twfe')} & {g('fd')}\\\\\n"
    if k!='hybrid': t+='\\addlinespace[1.5pt]\n'
open(O+'/tab_mask.tex','w').write(t+'\\bottomrule\\end{tabular}\\end{table*}\n')
def c(v,ref=False,best=False):
    if v is None: return '-- & --'
    r=f"{v['rmse']:.3f}"
    if ref: return r+' & --'
    s=lambda x:m(x) if round(x,3)<=0 else f'+{x:.3f}'
    return (f'\\textbf{{{r}}}' if v['hi']<0 else r)+f" & {s(v['diff'])} [{m(v['lo'])}, {m(v['hi'])}]"
D,Y,F,G=V['district'],V['time_year'],V['time_forward'],V['gp']
row=lambda n,a,b,f,ref=False:f"{n} & {c(a,ref)} & {c(b,ref)} & {c(f,ref)}\\\\\n"
hd=lambda s:"\\rowcolor{black!8}\\multicolumn{7}{l}{\\textit{"+s+"}}\\\\\n"
t=r"""\begin{table*}[t]
\caption{Yield error (RMSE, t/ha) in 61 districts, 2017--2024, change from the baseline, and 95\% interval (bold: below zero).}
\label{tab:main}\centering\footnotesize\setlength{\tabcolsep}{4.5pt}
\begin{tabular}{lcccccc}\toprule
& \multicolumn{2}{c}{Held-out districts} & \multicolumn{2}{c}{Held-out years} & \multicolumn{2}{c}{Later years}\\
Input & RMSE & Change & RMSE & Change & RMSE & Change\\\midrule
"""
t+=row('Baseline (calendar or trend)',D['calendar'],Y['trend'],F['trend'],True)
t+=hd('Satellite features alone')
L=(('NDVI (3 metrics)','ndvi'),('NDVI (12 dates)','ndvi12'),('TESSERA','tessera'),('AlphaEarth','aef'))
for n,k in L: t+=row(n+', ridge',D[k],None,None)
t+=row('AlphaEarth, random forest',X['rf|aef'],None,None)+row('AlphaEarth, support vector machine',X['svr|aef'],None,None)
t+=hd('Baseline + satellite features')
for n,k in L: t+=row(n+', ridge',D['cal+'+k],Y['trend+'+k],F['trend+'+k])
t+=row('AlphaEarth, random forest',X['rf|cal+aef'],None,None)+row('AlphaEarth, support vector machine',X['svr|cal+aef'],None,None)
t+=hd('Yield history, without satellite data')
t+=row('Adjacent seasons (average)',None,Y['nearest year(s)'],F['nearest year(s)'])+row('Trend + first-order autoregression',None,Y['AR(1) residual'],F['AR(1) residual'])
t+=row('Gaussian process (geography)',*[G[s+'|geo'] for s in('district','year','forward')])
t+=hd('Gaussian process (geography) + satellite features')
for n,k in L[1:]: t+=row(n,*[G[f'{s}|geo+x:{k}'] for s in('district','year','forward')])
open(O+'/tab_main.tex','w').write(t+'\\bottomrule\\end{tabular}\\end{table*}\n')
S=V['subspace'];t=r"""\begin{table}[t]
\caption{Yield variation explained and year accuracy (chance 12.5\%) in held-out districts, for all features and for their two parts.}
\label{tab:sub}\centering\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{lcccccc}\toprule
& \multicolumn{2}{c}{All features} & \multicolumn{2}{c}{Year directions} & \multicolumn{2}{c}{Rest}\\
Input & Yield & Year & Yield & Year & Yield & Year\\\midrule
"""
for n,k in L[1:]: t+=n+''.join(f" & {m(100*S[f'{k}|{q}']['r2'],1)}\\% & {100*S[f'{k}|{q}']['acc']:.1f}\\%" for q in('all','year','rest'))+'\\\\\n'
open(O+'/tab_sub.tex','w').write(t+'\\bottomrule\\end{tabular}\\end{table}\n')
