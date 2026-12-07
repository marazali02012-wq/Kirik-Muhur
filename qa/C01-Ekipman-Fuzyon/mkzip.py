import zipfile,sys,hashlib,zlib
src,dst=sys.argv[1:3];b=open(src,'rb').read()
zi=zipfile.ZipInfo('index.html',date_time=(2026,12,7,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=0o644<<16
with zipfile.ZipFile(dst,'w') as z: z.writestr(zi,b,compresslevel=9)
print('html_sha256',hashlib.sha256(b).hexdigest(),'bytes',len(b),'crc32','%08x'%(zlib.crc32(b)&0xffffffff))
z=open(dst,'rb').read();print('zip_sha256',hashlib.sha256(z).hexdigest(),'bytes',len(z))
with zipfile.ZipFile(dst) as zz: print('zip_test',zz.testzip())
