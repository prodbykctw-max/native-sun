from PIL import Image
W=Image.new('RGB',(2048,1024))
for i,f in enumerate(['body.jpg','body_n.jpg','h12.jpg','h04.jpg']): W.paste(Image.open('src/'+f).resize((512,512)),(i*512,0))
W.crop((0,0,2048,512)).save('out/tex.jpg')
