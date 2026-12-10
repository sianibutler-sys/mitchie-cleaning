"""One-time: crops stills from Mitchie's public TikTok videos and Google Business photos into web files.
TikTok frames were captured from the official embed player (tiktok.com/embed/v2/<id>) at 2.53x."""
from PIL import Image, ImageOps, ImageEnhance
T="/tmp/claude-tool-results/70e6a905-9acb-5819-81a4-966713452a6d/mcp-remote-browser-blob-"
C={ # name: (blob, box, flip, width)
 "nasaa-mopping": ("1796433902669-ak1c4g-9f7865da", (0,418,700,1293), False, 900),
 "nasaa-mopping-2": ("1796433902668-t5cxgi-a37c7e69", (0,418,700,1293), False, 900),
 "living-room": ("1796433902669-d7qwnk-f0dd3ed0", (0,418,700,1293), False, 900),
 "nasaa": ("1796433963629-reqiii-65a2d564", (60,262,760,1137), True, 900),
 "kitchen-oven": ("1796434000154-i44vo6-9125258b", (0,118,700,993), False, 900),
 "closet": ("1796433800586-ucbq18-e0961b4b", (40,118,790,598), False, 900),
 "crew-office": ("1796433864503-lfbmx8-5230ab00", (255,22,991,943), False, 900),
 "crew-move": ("1796433864503-9uku4w-95be5f94", (279,22,967,943), False, 900),
}
for name,(b,box,flip,w) in C.items():
    im=Image.open(T+b+".png").convert("RGB").crop(box)
    if flip: im=ImageOps.mirror(im)
    if im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    im=ImageEnhance.Sharpness(im).enhance(1.15)
    im.save(f"assets/{name}.jpg",quality=84,optimize=True,progressive=True)
    print(name,im.size)

# Instagram stills, captured from the public profile embed (instagram.com/mitchie_cleaning/embed) at 4x, Dec 10, 2026
IG={ # name: (blob, box)
 "ig-pink": ("1796913256942-5zixsx-22bf18c2", (0,0,776,776)),
 "ig-guess": ("1796913256943-jxzaef-6d4a7e37", (0,0,776,776)),
 "ig-deep": ("1796913287422-j9hbab-c1bccc0e", (0,0,776,776)),
 "nasaa-face": ("1796913256942-5zixsx-22bf18c2", (150,40,650,540)),
}
for name,(b,box) in IG.items():
    im=Image.open(T+b+".png").convert("RGB").crop(box)
    if name=="nasaa-face": im=im.resize((300,300),Image.LANCZOS)
    im.save(f"assets/{name}.jpg",quality=84,optimize=True,progressive=True); print(name,im.size)
# a square still of the cleaning reset video (before)
im=Image.open(T+"1796433800586-1cgajr-249888de.png").convert("RGB"); print("reset src",im.size)
im=Image.open(T+"1796433800586-1cgajr-249888de.png").convert("RGB").crop((0,140,822,962))
im.resize((776,776),Image.LANCZOS).save("assets/reset.jpg",quality=84,optimize=True,progressive=True)
