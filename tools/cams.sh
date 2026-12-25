# same six cameras every time: tools/cams.sh <tag> [html]   -> out/<tag>_*.jpg
T=$1; cd "$(dirname "$0")/.."; [ -n "$2" ] && { cp dist/index.html /tmp/keep.html; cp "$2" dist/index.html; }
S='n.S.free=true;const c=n.cam;const at=(p,q,f)=>{c.position.set(...p);c.lookAt(...q);c.fov=f;c.updateProjectionMatrix();c.updateMatrixWorld()};document.querySelector("#hud").hidden=true;n.fx.sp.l.forEach(e=>e.t=e.life);n.fx.tick(0);'
python3 tools/shot.py 1280x720 ${T}_street:"n.begin();hideCard();n.S.free=true;n.S.pos.set(3,1,64);go(1.5);$S at([4,1.7,70],[-3,7,0],58)" ${T}_wall:"$S at([4,2.2,46],[13,3.2,28],48)" ${T}_roof:"n.S.pos.set(20,60,120);go(1);$S at([30,62,130],[-10,38,40],55)" ${T}_river:"n.S.pos.set(500,12,60);go(1);$S at([462,6,66],[470,8,-60],62)" ${T}_face:"n.S.pos.set(0,118,150);n.S.yaw=0;go(2);const p=n.hero.g.position;$S at([p.x-.4,p.y+1.72,p.z-.95],[p.x,p.y+1.6,p.z],34)" ${T}_sky:"$S at([0,150,190],[20,60,-60],60)" | grep -E 'ERR'
[ -n "$2" ] && cp /tmp/keep.html dist/index.html
cd out && montage ${T}_street.jpg ${T}_wall.jpg ${T}_roof.jpg ${T}_river.jpg ${T}_face.jpg ${T}_sky.jpg -tile 2x3 -geometry 900x506+3+3 $T.jpg
