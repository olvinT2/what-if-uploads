import sys
from PIL import Image
tag=sys.argv[1]; fs=sys.argv[2].split(",")
ims=[Image.open(f'/home/claude/larp/renders/{tag}/still_{int(f):04d}.png') for f in fs]
w,h=ims[0].size; o=Image.new('RGB',(w*len(ims)+10*(len(ims)-1),h),'white')
for i,im in enumerate(ims): o.paste(im,(i*(w+10),0))
o.save('/tmp/contact.png')
