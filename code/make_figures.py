"""Figures 3 to 5 of the paper, all values read from results/*.json. usage: python code/make_figures.py OUTDIR"""
import json,os,sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;import figure_style as b
from matplotlib.patches import Patch
O=sys.argv[1];os.makedirs(O+'/fig',exist_ok=True);b.apply();plt.rcParams.update({'savefig.dpi':600,'font.size':7,'axes.labelsize':7.2,'xtick.labelsize':6.8,'ytick.labelsize':6.6,'legend.fontsize':6.6})
R=json.load(open('results/ndvi_slopes_64.json'));E=json.load(open('results/checks_alphaearth_boro2017.json'));T=json.load(open('results/checks_tessera_boro2017.json')) if os.path.exists('results/checks_tessera_boro2017.json') else None
# trend
d=R['yr64'];y=sorted(d['yld'],key=int);x=[int(i) for i in y];f,a=plt.subplots(figsize=(3.45,1.55));c=a.twinx()
l1,=a.plot(x,[d['yld'][i] for i in y],'-o',c='#2E7D4F',ms=3.5,lw=1.4);l2,=c.plot(x,[d['mean'][i] for i in y],'--s',c='#3B7FB5',ms=3.2,lw=1.4)
a.set_ylabel('Yield (t/ha)',color='#2E7D4F');c.set_ylabel('Mean NDVI',color='#3B7FB5');c.grid(False);c.spines['right'].set_visible(True);c.spines['right'].set_color(b.SPINE);a.set_xticks(x);a.legend([l1,l2],['Boro yield','Mean NDVI'],loc='lower center',bbox_to_anchor=(.5,1),ncol=2);f.tight_layout(pad=.3);f.savefig(O+'/fig/trend.pdf');plt.close()
# masks: grouped bars with two standard errors
M=['none','cropland','boro2017','hybrid'];L=['No mask','Cropland','Boro 2017','Yearly hybrid'];f,a=plt.subplots(figsize=(3.45,1.75));h=[]
for j,(s,l,c) in enumerate([('fe','District effects',b.P['blue']),('fe_trend','+ linear trend',b.P['lavender']),('twfe','+ year effects',b.P['salmon'])]):
    q=[R['m64'][m]['mean'][s] for m in M];b.bar(a,np.arange(4)+(j-1)*.27,[v['b'] for v in q],.25,c);a.errorbar(np.arange(4)+(j-1)*.27,[v['b'] for v in q],yerr=[2*v['se'] for v in q],fmt='none',ecolor='#555555',elinewidth=.7,capsize=1.6,capthick=.7);h.append(Patch(facecolor=c,hatch='xx',edgecolor='white',label=l))
a.axhline(0,c='#444444',lw=.7);a.set_xticks(range(4));a.set_xticklabels(L);a.tick_params(axis='x',length=0);a.set_ylabel('Slope (t/ha per SD)');a.legend(handles=h,loc='lower center',bbox_to_anchor=(.5,1),ncol=3,columnspacing=1);f.tight_layout(pad=.3);f.savefig(O+'/fig/masks.pdf');plt.close()
# embeddings: raw / exchanged / year average removed, against the calendar
S=[('NDVI\n(12 dates)',E,'ndvi12')]+([('TESSERA',T,'aef')] if T else [])+[('AlphaEarth',E,'aef')];f,a=plt.subplots(figsize=(3.45,1.95));h=[]
for j,(l,c,g) in enumerate([('Own district',b.P['green'],lambda r,k:r['district_cv'][k]['r2w']),('Another district',b.P['amber'],lambda r,k:r['placebo'][k]['placebo']),('Yearly average removed',b.P['salmon'],lambda r,k:r['district_cv'][k+'_yc']['r2w'])]):
    for i,(_,r,k) in enumerate(S):
        v=100*g(r,k);b.bar(a,i+(j-1)*.27,v,.25,c);hi=v>10;a.text(i+(j-1)*.27,v-.7 if hi else max(v,0)+.5,f'{v:.1f}'.replace('-','\u2212'),ha='center',va='top' if hi else 'bottom',fontsize=6.2,bbox=dict(fc='white',ec='none',pad=.6,alpha=.85) if hi else None)
    h.append(Patch(facecolor=c,hatch='xx',edgecolor='white',label=l))
cal=100*E['district_cv']['calendar']['r2w'];a.axhline(cal,c='#C0392B',lw=1.1,ls='--');a.text(-.45,cal+.35,'Calendar only, no satellite data',color='#C0392B',fontsize=6.4,va='bottom')
a.axhline(0,c='#444444',lw=.7);a.set_ylim(-2.5,cal+3.6);a.set_xticks(range(len(S)));a.set_xticklabels([s[0] for s in S]);a.tick_params(axis='x',length=0);a.set_ylabel('Yield variance explained (%)');a.legend(handles=h,loc='lower center',bbox_to_anchor=(.47,1),ncol=3,columnspacing=.9,handletextpad=.4);f.tight_layout(pad=.3);f.savefig(O+'/fig/embed.pdf');plt.close()
