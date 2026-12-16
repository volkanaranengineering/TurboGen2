function r=tg400_rectifier(g,p)
% Averaged AC->DC conversion, separately accounted efficiency/loss map.
v=g.Vphase_rms;i=g.Iline_rms;
r.map_inside=v>=p.rect_V(1)&&v<=p.rect_V(end)&&i>=p.rect_I(1)&&i<=p.rect_I(end);
v=min(max(v,p.rect_V(1)),p.rect_V(end));i=min(max(i,p.rect_I(1)),p.rect_I(end));
r.eta=tg400_map2(p.rect_V,p.rect_I,p.rect_eta,v,i);
r.dc_W=r.eta*g.ac_W;r.loss_W=g.ac_W-r.dc_W;
end
