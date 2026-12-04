"""Revision analysis (manuscript version submitted to Environmental and Ecological Statistics).

Reproduces every number added in the revision -- robust vs variance-based reference error,
the 1999-campaign sensitivity, pair vs campaign (cluster) bootstrap intervals, campaign and
height dependence, the sample-size calculation and the Alpine error decomposition -- and draws
Fig. 1, Fig. 3 and Fig. 4 of the manuscript. Fig. 2 and Fig. 5 come from
notebooks/reference_error_analysis.ipynb.

Run from anywhere:  python src/revision_analysis.py
Reads only data/raw/. Writes results/revision/ (results_revision.json, tables) and figures/.
Figures carry no in-figure titles; panel letters only (journal style).
"""
import os
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get('GROUND_DATA_DIR', os.path.join(REPO, 'data', 'raw'))
OUTD = os.path.join(REPO, 'results', 'revision'); FIGD = os.path.join(REPO, 'figures')
os.makedirs(OUTD, exist_ok=True); os.makedirs(FIGD, exist_ok=True)
def dp(name): return os.path.join(DATA, name)
def op(name): return os.path.join(OUTD, name)
import numpy as np, pandas as pd, json
from scipy import stats
rng=np.random.default_rng(42); out={}
mad=lambda v: stats.median_abs_deviation(v,scale='normal')/np.sqrt(2)
sdr=lambda v: np.std(v,ddof=1)/np.sqrt(2)
mp=pd.read_csv(dp("Measurement_precision_of_1999_2018_canopy_heights_data.csv"),header=None,names=['year','plot','y','x','h1','h2'])
unc=mp[(mp.h1<1500)&(mp.h2<1500)].copy(); unc['d']=(unc.h1-unc.h2)/100; unc['mh']=(unc.h1+unc.h2)/200
d=unc.d.values; n=len(d)
print('n',n,'sigma',sdr(d),'robust',mad(d),'kurt',stats.kurtosis(d),'tail share',(d[np.abs(d)>2]**2).sum()/((d-d.mean())**2).sum(), (d[np.abs(d)>2]**2).sum()/(d**2).sum())
print('per-year remeasured points total', mp.groupby('year').size().describe()[['min','mean','max']].tolist(), 'plots per year', mp.groupby('year')['plot'].unique().head(3).tolist())
big=unc[unc.d.abs()>1].sort_values('year'); print(big.to_string())
print('gross>2: years',unc[unc.d.abs()>2].year.unique(), 'signs', np.sign(unc[unc.d.abs()>2].d).tolist())
print('gross>1 count by year', unc[unc.d.abs()>1].groupby('year').size().to_dict())
# 1999 detail
u99=unc[unc.year==1999]; print('1999 n',len(u99),'plots',u99['plot'].unique(),'mad',mad(u99.d),'sd',sdr(u99.d), 'mean d',u99.d.mean())
ex=unc[unc.year!=1999].d.values
print('ex1999 n',len(ex),'sigma',sdr(ex),'robust',mad(ex),'kurt',stats.kurtosis(ex),'max',np.abs(ex).max(),'frac>1',(np.abs(ex)>1).mean(), 'mean',ex.mean(), stats.ttest_1samp(ex,0).pvalue)
# excluding the six >2 m pairs only
e6=d[np.abs(d)<=2]; print('ex six: sigma',sdr(e6),'kurt',stats.kurtosis(e6))
out.update(n=n,sigma=sdr(d),robust=mad(d),kurt=stats.kurtosis(d),ex99_n=len(ex),ex99_sigma=sdr(ex),ex99_robust=mad(ex),ex99_kurt=stats.kurtosis(ex),ex99_max=np.abs(ex).max(),ex6_sigma=sdr(e6),ex6_kurt=stats.kurtosis(e6),s99=sdr(u99.d),m99=mad(u99.d),n99=len(u99))
# CIs: pair bootstrap vs campaign (cluster) bootstrap
B=5000; pb=[sdr(rng.choice(d,n)) for _ in range(B)]
yrs=unc.year.unique(); grp={y:unc[unc.year==y].d.values for y in yrs}
cb=[]; ck=[]
for _ in range(B):
    s=np.concatenate([grp[y] for y in rng.choice(yrs,len(yrs))]); cb.append(sdr(s)); ck.append(stats.kurtosis(s))
print('pair CI',np.percentile(pb,[2.5,97.5]),'cluster CI',np.percentile(cb,[2.5,97.5]),'cluster kurt CI',np.percentile(ck,[2.5,97.5]), 'P(boot has no 1999)',(1-1/20)**20)
out.update(pairCI=list(np.percentile(pb,[2.5,97.5])),clusterCI=list(np.percentile(cb,[2.5,97.5])),clusterKurtCI=list(np.percentile(ck,[2.5,97.5])))
# by year
g=unc.groupby('year').d; sy=pd.DataFrame({'n':g.size(),'sd':g.apply(sdr),'mad':g.apply(mad)}); sy.to_csv(op('T_sigma_by_year_v2.csv')); print(sy.round(3).T.to_string())
Y=sy.index.values.astype(float)
for nm,col,mask in [('sd all','sd',Y>0),('mad all','mad',Y>0),('sd ex99','sd',Y>1999),('mad ex99','mad',Y>1999)]:
    lr=stats.linregress(Y[mask],sy[col][mask]); sp=stats.spearmanr(Y[mask],sy[col][mask]); print(nm,'slope cm/yr',lr.slope*100,'p',lr.pvalue,'rho',sp[0],'p',sp[1],'range',sy[col][mask].min(),sy[col][mask].max())
    out[nm.replace(' ','_')]=dict(slope=lr.slope,p=lr.pvalue,rho=sp[0],prho=sp[1],lo=sy[col][mask].min(),hi=sy[col][mask].max())
# height dependence
bins=[0,3.5,6,8,10,12,13.5,15]; unc['hb']=pd.cut(unc.mh,bins)
hb=unc.groupby('hb',observed=True).agg(mid=('mh','mean'),n=('d','size'),sd=('d',sdr),mad=('d',mad)); ex_=unc[unc.year!=1999].groupby('hb',observed=True).d.apply(sdr); hb['sd_ex99']=ex_; hb['relmad']=100*hb['mad']/hb['mid']; print(hb.round(3).to_string()); hb.to_csv(op('T_sigma_by_height_v2.csv'))
for nm,sub in [('all',unc),('ex99',unc[unc.year!=1999])]:
    sp=stats.spearmanr(sub.mh,sub.d.abs()); print('|d| vs h',nm,sp); out['absd_h_'+nm]=[sp[0],sp[1]]
lr=stats.linregress(hb.mid,hb['mad']); print('mad vs h',lr.slope,lr.pvalue); out['mad_h']=[lr.slope,lr.pvalue]
# sample size
k=stats.kurtosis(d); print('n20',(k+2)/(4*.04),'n20 ex99',(stats.kurtosis(ex)+2)/(4*.04))
out.update(n20=(k+2)/.16,n20_ex99=(stats.kurtosis(ex)+2)/.16)
# -------- Alpine
pe=pd.read_csv(dp("pellizzano_itc_data.csv")); mt=pe.dropna(subset=['H_F_m'])
x=mt.H_F_m.values;y=mt.Height_m.values;res=y-x; bias=res.mean(); sd=res.std(ddof=1); mse=(res**2).mean(); r2=np.corrcoef(x,y)[0,1]**2; varx=x.var(ddof=1)
rs=stats.median_abs_deviation(res,scale='normal'); c=res-np.median(res)
print('alp bias',bias,'median',np.median(res),'sd',sd,'robust sd',rs,'kurt',stats.kurtosis(res),'frac>2 from median',(np.abs(c)>2).mean(),'n>2',(np.abs(c)>2).sum(),'tail var share',(c[np.abs(c)>2]**2).sum()/(c**2).sum(), 'neg tail',(c<-2).sum(),'pos tail',(c>2).sum())
bsd=[]; brs=[]
for _ in range(5000):
    s=rng.choice(res,len(res)); bsd.append(s.std(ddof=1)); brs.append(stats.median_abs_deviation(s,scale='normal'))
print('sd CI',np.percentile(bsd,[2.5,97.5]),'robust CI',np.percentile(brs,[2.5,97.5]))
print('bias t p',stats.ttest_1samp(res,0).pvalue,'bias share MSE',bias**2/mse)
sig_max=np.sqrt((1-r2)*varx); print('sigma_ref max from r2 (lambda>=r2):',sig_max)
for s in [0.1468,0.4551]:
    print(s,'share rand var',s**2/sd**2,'prod sd',np.sqrt(sd**2-s**2),'r2max',1-s**2/varx)
print('robust: share at 0.147 of robust var',0.1468**2/rs**2,'prod robust sd',np.sqrt(rs**2-0.1468**2))
out.update(alp=dict(bias=bias,sd=sd,rs=rs,kurt=stats.kurtosis(res),frac2=(np.abs(c)>2).mean(),n2=int((np.abs(c)>2).sum()),tailshare=(c[np.abs(c)>2]**2).sum()/(c**2).sum(),sdCI=list(np.percentile(bsd,[2.5,97.5])),rsCI=list(np.percentile(brs,[2.5,97.5])),biasshare=bias**2/mse,sigmax=sig_max,mse=mse,r2=r2,varx=varx))
json.dump(out,open(op('results_revision.json'),'w'),indent=1,default=float)


# ===================== figures (Fig1, Fig3, Fig4) =====================
# NOTE: reads T_sigma_by_height_v2.csv / T_sigma_by_year_v2.csv written above; writes to figs/
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C=dict(blue='#1F6FB2',orange='#D9700F',teal='#00958A',purple='#8A4FC0',ink='#1a1a1a',mid='#5c5c5c',grid='#dcdcdc',surf='#fcfcfb')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.linewidth':.7,'axes.edgecolor':C['mid'],'axes.labelcolor':C['ink'],'text.color':C['ink'],'xtick.color':C['mid'],'ytick.color':C['mid'],'xtick.labelsize':7.5,'ytick.labelsize':7.5,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':C['surf'],'axes.facecolor':C['surf'],'legend.frameon':False,'legend.fontsize':6.6,'savefig.dpi':400,'savefig.bbox':'tight'})
def tag(ax,t,dx=-0.16,dy=1.10): ax.text(dx,dy,t,transform=ax.transAxes,fontsize=10,fontweight='bold',va='bottom')
def gridy(ax): ax.grid(axis='y',color=C['grid'],lw=.6,zorder=0); ax.set_axisbelow(True)
mad=lambda v: stats.median_abs_deviation(v,scale='normal')/np.sqrt(2); sdr=lambda v: np.std(v,ddof=1)/np.sqrt(2)
mp=pd.read_csv(dp("Measurement_precision_of_1999_2018_canopy_heights_data.csv"),header=None,names=['year','plot','y','x','h1','h2'])
unc=mp[(mp.h1<1500)&(mp.h2<1500)].copy(); unc['d']=(unc.h1-unc.h2)/100; unc['mh']=(unc.h1+unc.h2)/200
S=sdr(unc.d); Rb=mad(unc.d)
# ---- Fig 1
fig,ax=plt.subplots(2,2,figsize=(7.2,5.4))
a=ax[0,0]; a.axhline(0,color=C['mid'],lw=.7)
o=unc[unc.year!=1999]; n9=unc[unc.year==1999]
a.scatter(o.mh,o.d,s=9,color=C['blue'],alpha=.45,edgecolor='none',zorder=3,label='2000–2018 campaigns')
a.scatter(n9.mh,n9.d,s=13,color=C['orange'],alpha=.9,edgecolor='none',zorder=4,label='1999 campaign')
sd=unc.d.std(ddof=1); m=unc.d.mean()
for v in [m+1.96*sd,m-1.96*sd]: a.axhline(v,color=C['mid'],lw=1,ls='--',zorder=2)
a.text(14.9,m+1.96*sd+.15,'95% limits of agreement',ha='right',fontsize=6.3,color=C['mid'])
a.set_xlabel('Mean of the two visits (m)'); a.set_ylabel('Visit 1 − visit 2 (m)'); a.set_ylim(-3,10.5); a.set_xlim(0,15.2)
a.legend(loc='center right',bbox_to_anchor=(1,.72)); tag(a,'a')
a=ax[0,1]; bins=np.arange(-4,10.01,.2)
a.hist([o.d,n9.d],bins=bins,stacked=True,color=[C['blue'],C['orange']],zorder=3,label=['2000–2018','1999'])
xg=np.linspace(-4,10,700)
a.plot(xg,stats.norm.pdf(xg,m,sd)*len(unc)*.2,color=C['ink'],lw=1.3,zorder=4,label='Gaussian, same SD')
a.set_yscale('symlog',linthresh=1); a.set_ylim(0,400); a.set_xlabel('Visit 1 − visit 2 (m)'); a.set_ylabel('Count (symlog)')
a.legend(loc='upper right'); gridy(a); tag(a,'b')
a=ax[1,0]; hb=pd.read_csv(op('T_sigma_by_height_v2.csv'))
a.plot(hb.mid,hb.sd,'-o',color=C['orange'],lw=1.3,ms=3.8,label='SD-based, all campaigns',zorder=4)
a.plot(hb.mid,hb.sd_ex99,'-s',color=C['blue'],lw=1.3,ms=3.5,label='SD-based, 1999 excluded',zorder=4)
a.plot(hb.mid,hb['mad'],'-^',color=C['purple'],lw=1.3,ms=3.8,label='robust (MAD-based)',zorder=5)
a.set_xlim(0,15); a.set_ylim(0,1.15); a.set_xlabel('Canopy height (m)'); a.set_ylabel('$\\sigma_{ref}$ (m)')
a.legend(loc='upper right'); gridy(a); tag(a,'c')
a=ax[1,1]; sy=pd.read_csv(op('T_sigma_by_year_v2.csv'))
a.plot(sy.year,sy.sd,'-o',color=C['orange'],lw=1.3,ms=3.8,label='SD-based',zorder=4)
a.plot(sy.year,sy['mad'],'-^',color=C['purple'],lw=1.3,ms=3.8,label='robust (MAD-based)',zorder=5)
a.set_xlabel('Year of repeatability campaign'); a.set_ylabel('$\\sigma_{ref}$ (m)'); a.set_xticks(range(2000,2019,4)); a.set_ylim(0,1.5); a.set_xlim(1998,2019)
a.legend(loc='upper right'); gridy(a); tag(a,'d')
fig.tight_layout(); fig.savefig(os.path.join(FIGD,'Fig1.png')); plt.close()
# ---- Fig 3
pe=pd.read_csv(dp("pellizzano_itc_data.csv")); mt=pe.dropna(subset=['H_F_m'])
x=mt.H_F_m.values;y=mt.Height_m.values;res=y-x; bias=res.mean(); sde=res.std(ddof=1); rs=stats.median_abs_deviation(res,scale='normal'); r2=np.corrcoef(x,y)[0,1]**2
fig,ax=plt.subplots(1,3,figsize=(7.4,3.0))
a=ax[0]; lim=(0,46); a.plot(lim,lim,color=C['mid'],lw=1,ls='--',zorder=3,label='1:1')
a.scatter(x,y,s=9,color=C['blue'],alpha=.5,edgecolor='none',zorder=4); a.set_xlim(lim); a.set_ylim(lim); a.set_aspect('equal')
a.set_xlabel('Field reference height (m)'); a.set_ylabel('ALS crown height (m)'); a.legend(loc='upper left'); tag(a,'a')
a.text(.97,.06,f'RMSE = {np.sqrt((res**2).mean()):.2f} m\nbias = {bias:+.2f} m\nSD = {sde:.2f} m\n$r^2$ = {r2:.3f}',transform=a.transAxes,ha='right',fontsize=6.6)
a=ax[1]; bins=np.arange(-4,6.01,.25)
a.hist(np.clip(res,-4,6),bins=bins,color=C['blue'],alpha=.85,zorder=3,label='observed')
xg=np.linspace(-4,6,500)
a.plot(xg,stats.norm.pdf(xg,bias,sde)*len(res)*.25,color=C['orange'],lw=1.5,zorder=4,label=f'Gaussian, SD {sde:.2f} m')
a.plot(xg,stats.norm.pdf(xg,np.median(res),rs)*len(res)*.25,color=C['purple'],lw=1.5,ls='--',zorder=4,label=f'Gaussian, robust SD {rs:.2f} m')
a.axvline(0,color=C['mid'],lw=.8); a.set_xlabel('ALS − field height (m)'); a.set_ylabel('Count'); a.set_ylim(0,270); a.legend(loc='upper left',fontsize=5.8); gridy(a); tag(a,'b')
a=ax[2]; s=np.linspace(0,sde,300); tot=sde**2
a.fill_between(s,0,100*(tot-s**2)/tot,color=C['blue'],alpha=.85,label='product',zorder=3)
a.fill_between(s,100*(tot-s**2)/tot,100,color=C['orange'],alpha=.85,label='field reference',zorder=3)
a.axvspan(sde,1.05,color=C['grid'],zorder=2); a.text((sde+1.05)/2,50,'not feasible:\n$\\sigma_{ref}$ > residual SD',rotation=90,ha='center',va='center',fontsize=6.2,color=C['mid'])
for s_,lab,col in [(Rb,'',C['purple']),(S,'',C['ink'])]:
    a.axvline(s_,color=col,lw=1.1,ls=':',zorder=5)
a.text(Rb+.015,45,f'La Selva robust\n({100*Rb**2/tot:.0f}% reference)',fontsize=6,color='white',va='top',zorder=6)
a.text(S+.015,97,f'La Selva pooled\n({100*S**2/tot:.0f}%)',fontsize=6,color='white',va='top',zorder=6)
a.set_xlim(0,1.05); a.set_ylim(0,100); a.set_xlabel('Assumed reference-error SD, $\\sigma_{ref}$ (m)'); a.set_ylabel('Share of random error variance (%)')
a.legend(loc='lower left'); tag(a,'c')
fig.tight_layout(); fig.savefig(os.path.join(FIGD,'Fig3.png')); plt.close()
# ---- Fig 4
fig,axx=plt.subplots(figsize=(4.0,3.0)); sdv=np.linspace(1,10,300)
for sg,lab,col in [(Rb,f'$\\sigma_{{ref}}$ = {Rb:.2f} m (La Selva, robust)',C['purple']),(S,f'$\\sigma_{{ref}}$ = {S:.2f} m (La Selva, pooled)',C['teal']),(1.0,'$\\sigma_{ref}$ = 1.0 m (illustrative)',C['orange'])]:
    axx.plot(sdv,100*sg**2/sdv**2,lw=2,color=col,label=lab,zorder=4)
sx=x.std(ddof=1); axx.axvline(sx,color=C['mid'],lw=1,ls='--',zorder=3); axx.text(sx+.12,29,f'Alpine\ndataset\n(SD {sx:.1f} m)',fontsize=6.2,color=C['mid'],ha='left',va='top')
axx.axvspan(2,3,color=C['grid'],alpha=.55,zorder=1); axx.text(3.15,29,'shaded: single-stand\ncampaigns (SD 2–3 m)',fontsize=6.2,color=C['mid'],ha='left',va='top')
axx.set_xlim(1,10); axx.set_ylim(0,30); axx.set_xlabel('SD of field heights in the validation set (m)'); axx.set_ylabel('Attenuation of the fitted slope (%)')
axx.legend(loc='center',bbox_to_anchor=(.55,.5),fontsize=6.5); gridy(axx)
fig.tight_layout(); fig.savefig(os.path.join(FIGD,'Fig4.png')); plt.close()
print(100*Rb**2/tot,100*S**2/tot)
