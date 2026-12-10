"""One-time: crops Mitchie's own job photos (captured from the slideshow on mitchiecleaning.com) into web files."""
from PIL import Image, ImageOps
import sys
T="/tmp/claude-tool-results/70e6a905-9acb-5819-81a4-966713452a6d/mcp-remote-browser-blob-"
C={ # name: (blob, box, target aspect w/h or None)
 "stove-before":("1796428454173-lsccls-fac28b70",(0,45,871,1215),0.8),
 "stove-after":("1796428430719-73bmzx-89264a87",(22,40,871,1172),0.8),
 "sink-before":("1796428454173-1qx3lr-6b1d45c1",(0,0,874,1280),0.8),
 "sink-after":("1796428454173-wkyn4n-fc0334c5",(0,0,874,1280),0.8),
 "floor-before":("1796428454174-0k3j7y-5c27dff6",(0,0,874,1212),0.8),
 "floor-after":("1796428454174-8eha5n-5508bf84",(0,0,874,1373),0.8),
 "night-flag":("1796428527292-b7y4n7-466d434e",(0,0,1096,1096),None),
}
for name,(b,box,asp) in C.items():
    im=Image.open(T+b+".png").convert("RGB").crop(box)
    if asp:
        w,h=im.size
        if w/h>asp: nw=int(h*asp); im=im.crop(((w-nw)//2,0,(w-nw)//2+nw,h))
        else: nh=int(w/asp); im=im.crop((0,(h-nh)//2,w,(h-nh)//2+nh))
    if im.width>900: im=im.resize((900,round(im.height*900/im.width)),Image.LANCZOS)
    im.save(f"assets/work/{name}.jpg",quality=82,optimize=True,progressive=True)
    print(name,im.size)
