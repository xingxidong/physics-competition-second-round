from pathlib import Path
p=Path(__file__).resolve().parents[2]/'chapters/ch01-diagrams.tex'
s=p.read_text()
# Retain the reference plane present in the original coordinate diagram.
s=s.replace('\\coordinate (H) at (\\xp,\\yp,0);',r'''\coordinate (H) at (\xp,\yp,0);
        \filldraw[fill=DeepBlue!3,draw=TextGray!50,thin]
          (-.2,-.15,0)--(2.0,-.15,0)--(2.0,1.9,0)--(-.2,1.9,0)--cycle;''',1)
start=s.index('  \\node[anchor=west] at (0,-1.4)')
end=s.index('  \\node[anchor=west] at (0,-3.45)',start)
s=s[:start]+r'''  \node[anchor=west] at (0,-1.4){(b) 圆偏振基矢、四种张量组合与横向无迹投影};
  \node at (1.1,-2.0){矢量偏振};
  \node at (5.2,-2.0){二阶张量积};
  \node at (10.4,-2.0){引力波偏振};
  % 螺旋线是绕传播轴的相位示意，不是质点的空间轨迹。
  \foreach \sgn/\yy/\col/\lab in {1/-3.0/DeepBlue/{+1},-1/-5.8/TextGray/{-1}}{
    \begin{scope}[shift={(.1,\yy)}]
      \draw[axis,thin] (-.1,0)--(2.0,-.35);
      \draw[\col,thick,domain=0:720,samples=100]
        plot ({1.8*\x/720+.09*cos(\sgn*\x)},{-.30*\x/720+.19*sin(\sgn*\x)});
      \node[below] at (.85,-.4){$\lambda=\lab$};
    \end{scope}
  }
  \draw[guide] (2.45,-2.35)--(2.45,-7.4);
  \draw[guide] (8.6,-2.35)--(8.6,-7.4);
  \foreach \row/\aa/\bb/\lam in {0/1/1/{+2},1/-1/-1/{-2},2/1/-1/0,3/-1/1/0}{
    \pgfmathsetmacro{\yy}{-2.7-1.35*\row}
    \begin{scope}[shift={(2.8,\yy)}]
      \foreach \sgn/\xx in {\aa/0,\bb/1.65}{
        \begin{scope}[xshift=\xx cm]
          \draw[axis,thin] (0,0)--(1.25,-.2);
          \draw[DeepBlue,thick,domain=0:720,samples=90]
            plot ({1.12*\x/720+.06*cos(\sgn*\x)},{-.17*\x/720+.13*sin(\sgn*\x)});
          \ifnum\sgn=1
            \node[below,font=\scriptsize] at (.55,-.25){$e_+$};
          \else
            \node[below,font=\scriptsize] at (.55,-.25){$e_-$};
          \fi
        \end{scope}
      }
      \node at (1.44,-.08){$\otimes$};
      \node at (3.15,-.08){$=$};
      \draw[axis,thin] (3.5,0)--(5.2,-.23);
      \ifnum\row<2
        \draw[DeepBlue,thick,domain=0:720,samples=100]
          plot ({3.5+1.55*\x/720+.06*cos(2*\aa*\x)},
                {-.20*\x/720+.13*sin(2*\aa*\x)});
        \draw[axis] (6.0,-.08)--(6.55,-.08);
        \draw[axis,thin] (6.85,0)--(8.5,-.23);
        \draw[DeepBlue,thick,domain=0:720,samples=100]
          plot ({6.85+1.5*\x/720+.06*cos(2*\aa*\x)},
                {-.20*\x/720+.13*sin(2*\aa*\x)});
        \node[below,font=\scriptsize] at (7.6,-.3){$\lambda=\lam$};
      \else
        \node[font=\small] at (7.55,-.08){横向无迹投影为零};
      \fi
      \node[below,font=\scriptsize] at (4.3,-.3){$\lambda=\lam$};
    \end{scope}
  }
''' + s[end:]
# Preserve all ten phase-ring diagrams below the reconstructed upper panels.
s=s.replace('(0,-3.45)','(0,-8.0)').replace('{-4.45-1.45*\\row}','{-9.0-1.45*\\row}').replace('-6.6','-11.15').replace('-6.5','-11.05')
# Restore both neighbouring radial positions and angles to the polar figure.
s=s.replace('\\node at (2.2,-.65){(a) 当前位置的标架};',r'''\coordinate (Pnext) at ({(sqrt(13)+.7)*cos(43.69)},{(sqrt(13)+.7)*sin(43.69)});
  \draw[guide] (PolarO)--(Pnext);
  \node[point,label=above right:$P'$] at (Pnext){};
  \node[labelclean,above left] at (1.12,1.38){$r+\dd r$};
  \draw[TextGray,thin] (.68,0) arc[start angle=0,end angle=43.69,radius=.68];
  \node[labelclean,left] at (.45,.85){$\theta+\dd\theta$};
  \node at (2.2,-.65){(a) 当前位置及相邻位置};''')
# Put a spatial Frenet frame alongside the already verified planar circle.
start=s.index('\\newcommand{\\figFrenet}')
end=s.index('\\newcommand{\\rTwoChOneRotatedBasis}',start)
part=s[start:end].replace('\\begin{tikzpicture}[scale=.88]', '\\begin{tikzpicture}[scale=.76,font=\\small]\n\\begin{scope}')
part=part.replace('\\end{tikzpicture}',r'''  \node at (.5,-.6){(a) 密切平面内的局部几何};
\end{scope}
\begin{scope}[xshift=9cm,yshift=1.1cm,x={(1cm,0cm)},y={(.65cm,.25cm)},z={(0cm,1cm)}]
  % Helix (R cos q, R sin q, h q), R=1.25, h=.5, at q=0.
  \pgfmathsetmacro{\hhR}{1.25}
  \pgfmathsetmacro{\hhH}{.5}
  \pgfmathsetmacro{\hhL}{sqrt(\hhR*\hhR+\hhH*\hhH)}
  \pgfmathsetmacro{\hhRho}{\hhL*\hhL/\hhR}
  \coordinate (HP) at (\hhR,0,0);
  \coordinate (HC) at ({\hhR-\hhRho},0,0);
  \fill[DeepBlue!4] ({\hhR-2*\hhRho},-1.3,-.52)--(\hhR,-1.3,-.52)
    --(\hhR,1.3,.52)--({\hhR-2*\hhRho},1.3,.52)--cycle;
  \draw[TextGray,thin,domain=0:360,samples=100]
    plot ({\hhR-\hhRho+\hhRho*cos(\x)},
          {\hhRho*sin(\x)*\hhR/\hhL},{\hhRho*sin(\x)*\hhH/\hhL});
  \draw[curve,domain=-155:200,samples=170]
    plot ({\hhR*cos(\x)},{\hhR*sin(\x)},{\hhH*pi*\x/180});
  \draw[guide] (HP)--(HC);
  \draw[vector] (HP)--++(0,{1.7*\hhR/\hhL},{1.7*\hhH/\hhL}) node[right]{$\uvec\tau$};
  \draw[vector] (HP)--++(-1.1,0,0) node[below]{$\uvec n$};
  \draw[component] (HP)--++(0,{-1.7*\hhH/\hhL},{1.7*\hhR/\hhL}) node[above]{$\uvec\beta$};
  \node[point,label=below right:$P$] at (HP){};
  \node[point,label=left:$C$] at (HC){};
  \foreach \q/\lab in {-24/Q,24/R}{
    \node[point,label=right:$\lab$] at ({\hhR*cos(\q)},{\hhR*sin(\q)},{\hhH*pi*\q/180}){};
  }
  \node[point,label=left:$O_s$] at ({\hhR*cos(-155)},{\hhR*sin(-155)},{\hhH*pi*(-155)/180}){};
  \node[anchor=west] at (-2,0,2.6){空间曲线与密切圆};
  \node at (0,0,-1.9){(b) 空间弗雷内标架};
\end{scope}
\end{tikzpicture}''')
part=part.replace('曲线在点 $P$ 的弗雷内标架和密切圆；$\\uvec\\beta$ 垂直纸面向外。','弗雷内标架与密切圆；(a) 的副法向朝纸面外，(b) 的副法向垂直于浅色密切平面。')
s=s[:start]+part+s[end:]
# State body-axis names and basis vectors together, as in the original.
s=s.replace('{$\\uvec\\xi$}', '{$\\xi,\\,\\uvec e_1$}').replace('{$\\uvec\\eta$}', '{$\\eta,\\,\\uvec e_2$}').replace('{$\\uvec\\zeta$}', '{$\\zeta,\\,\\uvec e_3$}')
p.write_text(s)
