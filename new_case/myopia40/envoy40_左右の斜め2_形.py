# envoy40 の左右の斜め・案2（2026-11-30、envoy_18・19 を見て）：上の縁から一定の幅（band）の帯だけ残し、その下を一定の角度（theta、水平から）の平らな面で削る
#   上面が7°傾いているので、斜めの高さは手前で低く奥で高い（底面の幅も手前で細く奥で太い）。手前・奥は 45°・7 のまま
#   python で直接動かすと、band・theta の組み合わせごとに、一番薄い所（空洞からケースの外まで）を表示する

import math
from build123d import *
W,D=241.2,92.0; T=math.radians(7); HF=15.6/math.cos(T)+2.0; HB=HF+D*math.tan(T)
TOP=Plane(origin=(0,0,(HF+HB)/2),x_dir=(1,0,0),z_dir=(0,-math.sin(T),math.cos(T)))
def z_top(y): return (HF+HB)/2+y*math.tan(T)
def make(band, theta):
    c=extrude(Rectangle(W,D),HB+10)&(TOP*Box(1000,1000,100,align=(Align.CENTER,Align.CENTER,Align.MAX)))
    th=math.radians(theta)
    for s in (1,-1):
        p0=Vector(s*W/2,0,z_top(0)-band)               # 上の縁から band 下の線の上の点
        u=Vector(0,math.cos(T),math.sin(T))            # 上の縁に平行
        v=Vector(-s*math.cos(th),0,-math.sin(th))      # 斜めに下へ（内側へ）
        n=u.cross(v).normalized()
        if n.dot(Vector(s,0,-1))<0: n=-n               # 外向き（削る側）
        pl=Plane(origin=p0,x_dir=u,z_dir=n)
        c=c-(pl*Box(2000,2000,200,align=(Align.CENTER,Align.CENTER,Align.MIN)))
    bf=[f for f in c.faces() if f.normal_at().Z<-0.999][0]
    c=chamfer([e for e in bf.outer_wire().edges() if abs(e.center().Y)>D/2-8 and abs(e.tangent_at(0.5).X)>0.99],7.0)
    env=c
    c=c-extrude(TOP*Pos(0,0,1.0)*RectangleRounded(229.6,77.2,1.5),-(16.6))
    cv=extrude(TOP*Pos(0,0,-0.01)*RectangleRounded(229.6,77.2,1.5),-15.59)
    out=Box(W+40,D+40,HB+40,align=(Align.CENTER,Align.CENTER,Align.MIN)).moved(Location((0,0,-20)))-env
    out=out-(TOP*Box(1000,1000,100,align=(Align.CENTER,Align.CENTER,Align.MIN)))
    bb=[f for f in c.faces() if f.normal_at().Z<-0.999][0].bounding_box()
    return c, cv.distance_to(out), bb
if __name__=='__main__':
    for band in (3,4,5):
        for theta in (74,76,78,80):
            try:
                c,m,bb=make(band,theta); print(band,theta,'valid',c.is_valid,'minwall',round(m,2),'bottom x',round(bb.min.X,1),round(bb.max.X,1),'y',round(bb.min.Y,1),round(bb.max.Y,1))
            except Exception as e: print(band,theta,'fail',e)
