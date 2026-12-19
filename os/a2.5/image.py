import os,sys,struct,tempfile,shutil,subprocess,uuid,argparse
from pathlib import Path as P
os.chdir(P(__file__).resolve().parent)
os.umask(0o077)
if not os.getuid():sys.exit('Run as ordinary user')
a=argparse.ArgumentParser()
a.add_argument('--loan',action='store_true')
a.add_argument('--serial',action='store_true')
a.add_argument('--mib',type=int,default=512)
a.add_argument('name')
opts=a.parse_args()
if not 384<=opts.mib<=14336 or P(opts.name).name!=opts.name or not opts.name.endswith('.img'):sys.exit('384..14336 MiB, new .img file only')
# Image output follows its build directory.
import stat

source = P(__file__).resolve().parent
output_dir = os.environ.get('ENOK_OUT_DIR')

if os.environ.get('ENOK_AUTH_DIR') is not None:
    if not output_dir:
        sys.exit(
            'Private authentication requires ENOK_OUT_DIR'
        )

if output_dir:
    build_out = P(output_dir).expanduser()

    if not build_out.is_absolute():
        sys.exit('Use absolute output path')

    build_out = build_out.resolve()

    if build_out == source or source in build_out.parents:
        sys.exit('Custom output must be outside source tree')

    st = build_out.stat()

    if (not stat.S_ISDIR(st.st_mode)
            or st.st_uid != os.getuid()
            or stat.S_IMODE(st.st_mode) != 0o700):
        sys.exit('Unsafe output directory')

    image_dir = build_out
else:
    build_out = source / 'out'

    if build_out.is_symlink():
        sys.exit('Unsafe default output')

    image_dir = source

dest = image_dir / opts.name

if dest.exists() or dest.is_symlink():
    sys.exit('Image already exists')

for name in ('linux', 'initrd.gz', 'home-id'):
    f = build_out / name

    if not f.is_file() or f.is_symlink():
        sys.exit('Invalid build artifact: ' + name)
M=1024**2
sd=P(os.getenv('SYSDIR','/usr/lib/syslinux'))
gd=os.getenv('GRUBDIR','/usr/lib/grub/x86_64-efi')
def run(*args):subprocess.run(args,check=True)
uid=uuid.UUID(hex=(build_out/'home-id').read_text().strip())
cmd='quiet panic=1 ip=off ipv6.disable=1 '+('console=ttyS0,115200' if opts.serial else 'console=tty1')
if opts.loan:
    if not opts.serial:sys.exit('loan needs --serial')
    cmd+=' enok.loan'
with tempfile.TemporaryDirectory(dir=image_dir) as tmp:
    w=P(tmp)
    boot=w/'boot.fat'
    boot.touch()
    os.truncate(boot,128*M)
    run('mkfs.fat','-F','32','-h','2048','-n','MATEBOOT',boot)
    run('syslinux','--install',boot)
    (w/'syslinux.cfg').write_text(('serial 0 115200\n' if opts.serial else '')+'DEFAULT mate\nPROMPT 0\nTIMEOUT 5\nLABEL mate\n KERNEL /linux\n INITRD /initrd.gz\n APPEND '+cmd+'\n')
    token='m'+uid.hex[:7]
    (w/token).touch()
    (w/'grub.cfg').write_text('search --no-floppy --file --set=root /'+token+'\nlinux /linux '+cmd+'\ninitrd /initrd.gz\nboot\n')
    run('grub-mkstandalone','-O','x86_64-efi','-d',gd,'--locales=','--fonts=','--themes=','--modules=part_msdos fat search search_fs_file linux normal','-o',w/'BOOTX64.EFI','boot/grub/grub.cfg='+str(w/'grub.cfg'))
    run('mmd','-i',boot,'::/EFI','::/EFI/BOOT')
    run('mcopy','-i',boot,w/'BOOTX64.EFI','::/EFI/BOOT/')
    run('mcopy','-o','-i',boot,w/'syslinux.cfg',w/token,sd/'modules/bios/ldlinux.c32',build_out/'linux',build_out/'initrd.gz','::/')
    img=w/'raw'
    with img.open('xb') as f:
        f.truncate(opts.mib*M)
        f.write((sd/'mbr/mbr.bin').read_bytes()[:440])
        f.seek(440);f.write(os.urandom(4));f.seek(446)
        for active,kind,start,size in [(128,239,1,128),(0,131,129,opts.mib-129)]:
            f.write(struct.pack('<B3sB3sII',active,b'\xfe\xff\xff',kind,b'\xfe\xff\xff',start*2048,size*2048))
        f.seek(510);f.write(b'\x55\xaa')
        f.seek(M)
        with boot.open('rb') as data:shutil.copyfileobj(data,f)
    run('mkfs.ext4','-q','-F','-b','4096','-U',str(uid),'-L','MATEHOME','-E','offset='+str(129*M)+',nodiscard',img,str((opts.mib-129)*256))
    os.link(img,dest)
    print(dest,uid,cmd)
