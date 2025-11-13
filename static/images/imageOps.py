from PIL import Image
import numpy as np
import os
from PIL import Image, ImageChops

# hdr=["home.png","services.png","user.png","quest.png","tick.png"]
# for f in os.listdir("."):
#     if f not in hdr: continue
#     if f[-4:]!=".png": continue
#

def img_edit(f):
    img = Image.open(f)#.resize((30,30))
    clrarr = np.array(img)
    for r in range(len(clrarr)):
        # print(clrarr[r])
        for px in range(len(clrarr[r])):
            clrarr[r][px][0] -= 50
            clrarr[r][px][1] -= 10
            clrarr[r][px][2] -= 10
        # print(clrarr[r]); break
    newimg = Image.fromarray(clrarr)
    newimg.save(f)

f="default_logo.png"
img_edit(f)
# img = Image.open(f)
# inv_img = ImageChops.invert(img)
# inv_img.save(f)

# gsimg = img.convert('L')
# gsimg.save("grey_logo.png")
# imgarr = np.array(gsimg)
# # print(imgarr[10,:])
# imgarr[imgarr>1] = 255
# newimg = Image.fromarray(imgarr)
# newimg.save("white_logo.png")