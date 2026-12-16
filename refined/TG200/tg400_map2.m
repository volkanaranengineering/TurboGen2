function z=tg400_map2(xs,ys,table,x,y)
% Bilinear interpolation on a bounded rectangular map, no extrapolation.
x=min(max(x,xs(1)),xs(end));y=min(max(y,ys(1)),ys(end));
i=find(xs<=x,1,'last');j=find(ys<=y,1,'last');i=min(i,numel(xs)-1);j=min(j,numel(ys)-1);
a=(x-xs(i))/(xs(i+1)-xs(i));b=(y-ys(j))/(ys(j+1)-ys(j));
z=(1-b)*((1-a)*table(j,i)+a*table(j,i+1))+b*((1-a)*table(j+1,i)+a*table(j+1,i+1));
end
