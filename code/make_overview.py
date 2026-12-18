"""Architecture figure (TikZ). Grid cells are real yield deviations, not illustrations."""
import pandas as pd,numpy as np,sys
p=pd.read_csv('results/panel_61districts.csv');p=p[p.y>=2017];Y=p.pivot(index='d',columns='y',values='yld');X=Y.sub(Y.mean(axis=1),axis=0);c=X.mean();A=X-c
D=['Rangpur','Bogura','Mymensingh','Jashore','Cumilla'];m=.35
def col(v):
    f=int(round(min(abs(v)/m,1)*85));return f"{'archG' if v>0 else 'archO'}!{f}!white"
def grid(x0,y0,M,w=.27):
    o=''
    for i,r in enumerate(M):
        for j,v in enumerate(r): o+=f"\\fill[{col(v)},draw=white,line width=.4pt] ({x0+j*w:.3f},{y0-i*w:.3f}) rectangle ++({w},-{w});\n"
    return o
G1=grid(3.80,.14,X.loc[D].values);G2=grid(7.62,1.28,[c.values]);G3=grid(7.62,-.16,A.loc[D].values)
t=r'''\definecolor{archG}{HTML}{335A30}\definecolor{archO}{HTML}{D9822B}\definecolor{archB}{HTML}{8FA9D6}\definecolor{archF}{HTML}{EEF4FC}
\begin{figure*}[t]\centering
\begin{tikzpicture}[font=\sffamily\scriptsize,>={Triangle[length=2mm,width=1.8mm]},
 hd/.style={font=\sffamily\footnotesize\bfseries},
 big/.style={draw=archG,line width=1.3pt,fill=archF},
 sub/.style={draw=black!75,line width=.6pt,fill=white,align=center},
 dsh/.style={draw=black!55,dashed,rounded corners=4pt,line width=.7pt},
 fl/.style={->,draw=archG,line width=1.3pt},
 num/.style={circle,draw=archG,line width=1pt,fill=white,inner sep=1.1pt,font=\sffamily\scriptsize\bfseries}]
% input
\node[hd] at (1.35,2.12) {Input};
\draw[dsh] (0,-2.0) rectangle (2.7,1.85);
\node[align=center] at (1.35,1.15) {\textcolor{archB!70!black}{\large\faSatellite}\\[2pt]\textbf{Satellite data}};
\node[align=center] at (1.35,.2) {NDVI (four masks)\\TESSERA (128-d)\\AlphaEarth (64-d)};
\draw[dsh] (.2,-.5)--(2.5,-.5);
\node[align=center] at (1.35,-1.22) {\textcolor{archG}{\large\faSeedling}\\[2pt]\textbf{Official Boro yield}\\64 districts};
% panel
\node[hd] at (4.8,2.12) {District--Year Panel};
\draw[big] (3.4,-2.0) rectangle (6.2,1.85);
\node[align=center] at (4.8,.52) {deviation from the\\district average $\tilde{x}_{it},\,\tilde{y}_{it}$};
'''+G1+r'''\node[rotate=90] at (3.6,-.53) {district};\node at (4.88,-1.42) {year (2017--2024)};
\draw[->,black!65,line width=.6pt] (4.8,1.1)--(4.8,.82);
\node[sub,draw=archG!70,minimum width=2.4cm] at (4.8,1.42) {average over\\the Boro mask};
% separation
\node[hd] at (8.7,2.12) {Trend Separation};
\draw[big] (7.0,-2.0) rectangle (10.4,1.85);
\node[align=center] at (8.7,1.5) {shared yearly average $c_t$};
'''+G2+r'''\node at (8.7,.78) {\textcolor{archO!85!black}{\faCalendar*}\; \textbf{calendar}};
\draw[black!35,dashed] (7.2,.5)--(10.2,.5);
\node[align=center] at (8.7,.2) {district-specific part $\tilde{x}_{it}-c_t$};
'''+G3+r'''\node at (8.7,-1.73) {\textcolor{archG}{\faSeedling}\; \textbf{district-specific signal}};
% checks
\node[hd] at (13.05,2.12) {PADDY Checks};
\draw[big] (11.2,-2.0) rectangle (14.9,1.85);
\foreach \i/\y/\a/\b in {1/1.33/Slope decomposition/{$\beta_{\mathrm D}=w\beta_{\mathrm C}+(1{-}w)\beta_{\mathrm{DY}}$},2/.4/Calendar baseline/{predict from the year alone},3/-.53/Yearly average removed/{predict from $\tilde{x}_{it}-c_t$},4/-1.46/Exchange (placebo)/{series of another district}}{
 \node[sub,minimum width=3.0cm,minimum height=.78cm] at (13.25,\y) {\textbf{\a}\\\b};\node[num] at (11.5,\y) {\i};}
% output
\node[hd] at (16.55,2.12) {Output};
\draw[dsh] (15.5,-4.05) rectangle (17.6,1.85);
\node[align=center] at (16.55,.1) {\textbf{Source of skill}\\[4pt]\textcolor{archO!85!black}{\large\faCalendar*}\\shared trend\\[3pt]or\\[3pt]\textcolor{archG}{\large\faSeedling}\\district-specific\\signal};
\draw[dsh] (15.7,-2.3)--(17.4,-2.3);
\node[align=center] at (16.55,-3.2) {\textcolor{archG}{\large\faChartLine}\\[2pt]\textbf{Predicted}\\\textbf{yield} $\hat{y}_{it}$};
% gp
\draw[big] (7.0,-4.05) rectangle (14.9,-2.6);
\node[hd,anchor=south west] at (7.0,-2.62) {};
\node[hd,align=center] at (5.1,-3.33) {Trend-Aware\\Gaussian Process};
\node[sub,minimum width=2.3cm,minimum height=.95cm] at (8.3,-3.33) {\textbf{shared trend}\\$\sigma_c^2e^{-|t-s|/\tau_c}$};
\node at (9.69,-3.33) {\large$+$};
\node[sub,inner sep=2pt,minimum width=3.4cm,minimum height=.95cm] at (11.63,-3.33) {\textbf{persistent regional deviation}\\$\sigma_r^2e^{-d_{ij}/\ell}e^{-|t-s|/\tau_r}$};
\node at (13.56,-3.33) {\large$+$};
\node[sub,inner sep=2pt,minimum width=.95cm,minimum height=.95cm] at (14.28,-3.33) {\textbf{noise}\\$\sigma_n^2$};
% flows
\draw[->,dashed,black!65,line width=.8pt] (2.7,0)--(3.4,0);
\draw[fl] (6.2,0)--(7.0,0);\draw[fl] (10.4,0)--(11.2,0);\draw[->,dashed,black!65,line width=.8pt] (14.9,0)--(15.5,0);
\draw[fl] (8.25,-2.0)--(8.25,-2.6);
\draw[->,dashed,black!65,line width=.8pt] (14.9,-3.33)--(15.5,-3.33);
\draw[fl] (1.35,-2.0)--(1.35,-4.4)--(11.4,-4.4)--(11.4,-4.05);
\node[fill=white,inner sep=2pt] at (4.6,-4.4) {similarity $d_{ij}$ between districts: geography, NDVI, TESSERA, or AlphaEarth};
\end{tikzpicture}
\caption{\textbf{Overview of PADDY.} The shared yearly average is separated from district-specific change, four checks locate the source of skill, and a Gaussian process predicts yield from yield history. Cells: yield above (green) or below (orange) average in five districts.}\label{fig:arch}\end{figure*}
'''
open(sys.argv[1],'w').write(t)
