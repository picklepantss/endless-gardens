import sys; from PIL import Image
out,cols,sz,*fs=sys.argv[1:]; cols=int(cols); sz=int(sz)
ims=[Image.open(f).convert('RGBA') for f in fs]; h=round(sz*max(i.height/i.width for i in ims))
rows=-(-len(fs)//cols); im=Image.new('RGB',(cols*sz,rows*h),(120,90,100))
for i,t in enumerate(ims):
    t.thumbnail((sz,h)); im.paste(t,((i%cols)*sz,(i//cols)*h),t)
im.save(out)
