#!/usr/bin/env python3
"""Assemble a fixed x86_64 USB guest as an ordinary user."""
import uuid, lzma, sys
import hashlib, os, pathlib, shutil, subprocess, tempfile
P = pathlib.Path
os.chdir(P(__file__).resolve().parent)
if not os.getuid():
    raise SystemExit("Run without sudo")
os.umask(0o022)
os.environ.update(LC_ALL='C', TZ='UTC')
def run(*args, **kwargs):
    return subprocess.run(args,check=True,**kwargs)
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def atomic_write(dest, data):
    fd, name = tempfile.mkstemp(
        prefix="." + dest.name + ".",
        dir=dest.parent
    )
    try:
        with os.fdopen(fd, "wb") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, dest)
    finally:
        if os.path.exists(name):
            os.unlink(name)
cache = P("cache")
# Separate public and private build outputs.
source = P(__file__).resolve().parent
auth_dir = os.environ.get("ENOK_AUTH_DIR")
output_dir = os.environ.get("ENOK_OUT_DIR")

if auth_dir is not None and not output_dir:
    raise SystemExit(
        "Private authentication requires ENOK_OUT_DIR"
    )

if output_dir:
    import stat

    out = P(output_dir).expanduser()

    if not out.is_absolute():
        raise SystemExit("Use absolute output path")

    out = out.resolve()

    if out == source or source in out.parents:
        raise SystemExit(
            "Custom output must be outside source tree"
        )

    if not out.is_dir():
        raise SystemExit("Create private output first")

    st = out.stat()

    if (st.st_uid != os.getuid()
            or stat.S_IMODE(st.st_mode) != 0o700):
        raise SystemExit("Unsafe output directory")

    if auth_dir is not None:
        auth = P(auth_dir).expanduser().resolve()

        if (out == auth
                or auth in out.parents
                or out in auth.parents):
            raise SystemExit(
                "Auth and output must be separate"
            )
else:
    out = P("out-reasoning")

    if out.is_symlink():
        raise SystemExit("Unsafe default output")

    if out.resolve().parent != source:
        raise SystemExit("Invalid default output")

for p in (cache,out):
    p.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(
    dir=out if output_dir else "."
) as temp:
    work = P(temp).resolve()
    dep = work/'dep'
    for line in P('inputs.lock').read_text().splitlines():
        sha,path = line.split()
        deb = cache/P(path).name
        if not deb.exists():
            part = work/'download'
            run('curl','-fLSs','--retry','2','https://deb.debian.org/debian/'+path,'-o',part)
            if digest(part)!=sha:
                raise SystemExit('download hash mismatch: '+path)
            part.replace(deb)
        if digest(deb)!=sha:
            raise SystemExit('cache hash mismatch: '+path)
        run('dpkg-deb','-x',deb,dep)
    # Reasoning extension: verified Debian packages.
    for line in P('reasoning-inputs.lock').read_text().splitlines():
        sha, url = line.split()
        deb = cache / P(url).name
        if not deb.exists():
            part = work / 'reasoning-download'
            run('curl', '-fLSs', '--retry', '2', url, '-o', part)
            if digest(part) != sha:
                raise SystemExit('Reasoning download hash mismatch')
            part.replace(deb)
        if digest(deb) != sha:
            raise SystemExit('Reasoning cache hash mismatch: ' + deb.name)
        run('dpkg-deb', '-x', deb, dep)

    root = work/'root'
    root.mkdir()
    for d in 'bin dev etc home proc run sys tmp opt/mates usr/share/licenses'.split():
        (root/d).mkdir(parents=True)
    shutil.copyfile('upstream/LICENSE',root/'usr/share/licenses/NuraOS')
    bb = root/'bin/busybox'
    shutil.copyfile(dep/'usr/bin/busybox',bb)
    bb.chmod(0o755)
    apps = run(bb,'--list',capture_output=True,text=True).stdout.split()
    for name in 'sh ls cat id mkdir mount sleep chmod chown poweroff setsid cttyhack su login passwd setpriv grep uname df du ps free vi date head tail cp mv rm wc echo clear stty stat sync umount insmod loadkmap'.split():
        if name not in apps:
            raise SystemExit('Missing applet '+name)
        (root/'bin'/name).symlink_to('busybox')
    run('gcc','-Wall','-Werror','-static','-Os','-s','guest/mate.c','-o',root/'bin/mate')
    for src,dest in [('resident','bin/resident'),('init','init'),('session','bin/session')]:
        shutil.copyfile('guest/'+src,root/dest)
        (root/dest).chmod(0o755)
    keymaps = root/'etc/keymaps'
    keymaps.mkdir()
    for name in ('us.bmap', 'jp106.bmap'):
        shutil.copyfile(
            P('guest/keymaps')/name,
            keymaps/name
        )
        (keymaps/name).chmod(0o644)

    (root/'etc/passwd').write_text('root:x:0:0:Owner:/home/root:/bin/sh\nallelse:x:1001:1001:Administrator:/home/allelse:/bin/sh\ncatalnid:!:1101:1101::/home/catalnid:/bin/false\nguest:!:1000:1000::/home/guest:/bin/sh\n')
    # Locked accounts are the default.
    def local_auth(account):
        import re
        import stat

        directory = os.environ.get('ENOK_AUTH_DIR')
        if directory is None:
            return '!'

        d = P(directory).expanduser()

        if not d.is_absolute():
            raise SystemExit('Use absolute auth path')

        d = d.resolve()
        source = P(__file__).resolve().parent

        if d == source or source in d.parents:
            raise SystemExit('Auth inside source tree')

        ds = d.stat()

        if (not stat.S_ISDIR(ds.st_mode)
                or ds.st_uid != os.getuid()
                or stat.S_IMODE(ds.st_mode) != 0o700):
            raise SystemExit('Unsafe auth directory')

        path = d / (account + '.hash')

        fd = os.open(
            path,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        )

        with os.fdopen(fd, 'r') as f:
            st = os.fstat(f.fileno())

            if (not stat.S_ISREG(st.st_mode)
                    or st.st_uid != os.getuid()
                    or stat.S_IMODE(st.st_mode) != 0o600):
                raise SystemExit('Unsafe auth file')

            value = f.read(256).strip()

        if not re.fullmatch(
            r"\$6\$[./0-9A-Za-z]{1,16}\$"
            r"[./0-9A-Za-z]{86}",
            value
        ):
            raise SystemExit('Invalid auth hash')

        return value

    owner_hash = local_auth('root')
    allelse_hash = local_auth('allelse')
    shadow = root/'etc/shadow'
    shadow.write_text(
        'root:' + owner_hash + ':0:0:99999:7:::\n'
        'allelse:' + allelse_hash + ':0:0:99999:7:::\n'
        'catalnid:!:0:0:99999:7:::\n'
        'guest:!:0:0:99999:7:::\n'
    )
    shadow.chmod(0o600)
    (root/'etc/group').write_text('root:x:0:\nallelse:x:1001:\ntty:x:5:\ncatalnid:x:1101:\nguest:x:1000:\n')

    # DEG16: independent reasoning service account.
    for filename, entry in (
        ('passwd', 'deg16:!:1116:1116:DEG16:/home/deg16:/bin/false'),
        ('shadow', 'deg16:!:0:0:99999:7:::'),
        ('group', 'deg16:x:1116:'),
    ):
        account_file = root / 'etc' / filename
        rows = account_file.read_text().splitlines()

        if any(row.split(':')[0] == 'deg16' for row in rows):
            raise SystemExit('Duplicate DEG16 account')

        if filename in ('passwd', 'group'):
            if any(row.split(':')[2] == '1116' for row in rows):
                raise SystemExit('UID/GID collision: 1116')

        if filename == 'passwd':
            if any(row.split(':')[3] == '1116' for row in rows):
                raise SystemExit('GID collision: 1116')

        with account_file.open('a') as f:
            f.write(entry + '\n')

    # DEG17: independent reasoning service account.
    for filename, entry in (
        ('passwd', 'deg17:!:1117:1117:DEG17:/home/deg17:/bin/false'),
        ('shadow', 'deg17:!:0:0:99999:7:::'),
        ('group', 'deg17:x:1117:'),
    ):
        account_file = root / 'etc' / filename
        rows = account_file.read_text().splitlines()

        if any(row.split(':')[0] == 'deg17' for row in rows):
            raise SystemExit('Duplicate DEG17 account')

        if filename in ('passwd', 'group'):
            if any(row.split(':')[2] == '1117' for row in rows):
                raise SystemExit('UID/GID collision: 1117')

        if filename == 'passwd':
            if any(row.split(':')[3] == '1117' for row in rows):
                raise SystemExit('GID collision: 1117')

        with account_file.open('a') as f:
            f.write(entry + '\n')

    false_bin = root / 'bin/false'
    if not false_bin.exists():
        false_bin.symlink_to('busybox')

    (root/'etc/os-release').write_text('NAME="e-Knockmate"\nID=enok\nVERSION_ID="a2.5"\n')
    (root/'etc/motd').write_text('A2.5 | persistent home | on-demand runtime\nTry: mate status ; mate ping ; id ; cat /etc/os-release ; ls /opt/mates ; free\nType exit to shut down. A2 READY\n')
    home_id = out/'home-id'
    import stat

    try:
        fd = os.open(
            home_id,
            os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        )
    except FileNotFoundError:
        uid = uuid.uuid4().hex
    else:
        with os.fdopen(fd, 'r') as f:
            st = os.fstat(f.fileno())
            if (not stat.S_ISREG(st.st_mode)
                    or st.st_uid != os.getuid()
                    or st.st_nlink != 1
                    or st.st_size > 64):
                raise SystemExit('Unsafe home-id')
            uid = uuid.UUID(f.read(64).strip()).hex
    (root/'etc/home-id').write_text(uid)
    for f in ('select.py','jp.py'):shutil.copyfile('guest/'+f,root/'etc'/f)
    (root/'lib64').mkdir()
    (root/'lib').mkdir()
    lib=dep/'usr/lib/x86_64-linux-gnu'
    for f in ('libc.so.6','libexpat.so.1','libz.so.1','libm.so.6','libcrypt.so.1'):shutil.copy(lib/f,root/'lib'/f)
    shutil.copy(lib/'ld-linux-x86-64.so.2',root/'lib64')
    (root/'usr/bin').mkdir()
    shutil.copy(dep/'usr/bin/python3.13',root/'usr/bin')
    shutil.copytree(dep/'usr/lib/python3.13',root/'usr/lib/python3.13',symlinks=True)
    shutil.copytree(dep/'etc/python3.13',root/'etc/python3.13',symlinks=True)
    (root/'bin/python3').symlink_to('/usr/bin/python3.13')
    # A2 administrator runtime
    run('sha256sum', '-c', '../sudo-runtime.lock',
        cwd='sudo-runtime')

    runtime = P('sudo-runtime')
    for f in runtime.rglob('*'):
        if f.is_symlink():
            if f.relative_to(runtime).as_posix() != 'usr/libexec/sudo/libsudo_util.so.0':
                raise SystemExit('Unexpected sudo runtime symlink')
            if os.readlink(f) != 'libsudo_util.so.0.0.0':
                raise SystemExit('Invalid sudo library symlink')

    shutil.copytree(runtime/'usr', root/'usr',
                    dirs_exist_ok=True, symlinks=True)

    # Normalize system directory permissions.
    for d in (root/'usr').rglob('*'):
        if d.is_dir() and not d.is_symlink():
            d.chmod(0o755)
    (root/'usr').chmod(0o755)

    plugin_dir = root/'usr/libexec/sudo'
    plugin_dir.chmod(0o755)
    for f in plugin_dir.iterdir():
        if f.is_file() and not f.is_symlink():
            f.chmod(0o644)

    (root/'usr/bin/sudo').chmod(0o4755)
    (root/'bin/sudo').symlink_to('/usr/bin/sudo')
    (root/'bin/visudo').symlink_to('/usr/sbin/visudo')

    (root/'var/log').mkdir(parents=True)

    (root/'etc/sudo.conf').write_text(
        'Plugin sudoers_policy sudoers.so\n'
        'Plugin sudoers_io sudoers.so\n'
        'Plugin sudoers_audit sudoers.so\n'
    )

    sudoers = root/'etc/sudoers'
    sudoers.write_text(
        'Defaults env_reset\n'
        'Defaults secure_path="/bin:/usr/bin:/usr/sbin"\n'
        'Defaults timestamp_timeout=0\n'
        'Defaults logfile="/var/log/sudo.log"\n'
        'root ALL=(ALL:ALL) ALL\n'
        'allelse ALL=(ALL:ALL) ALL\n'
    )
    sudoers.chmod(0o440)

    (dep/'lib').symlink_to('usr/lib')
    k=next((dep/'usr/lib/modules').iterdir()).name
    run('depmod','-b',dep,k)
    modules={}
    (root/'drivers').mkdir()
    for m in 'ext4 sd_mod xhci_pci uhci_hcd ehci_pci ohci_pci usb_storage uas hid_generic usbhid i8042 atkbd loop squashfs virtio_blk'.split():
        for line in run('modprobe','-d',dep,'-S',k,'--show-depends',m,capture_output=True,text=True).stdout.splitlines():
            if not line.startswith('insmod '):continue
            f=P(line.split()[1])
            if f in modules:continue
            target='drivers/'+str(len(modules))+'.ko'
            (root/target).write_bytes(lzma.decompress(f.read_bytes()) if f.suffix=='.xz' else f.read_bytes())
            modules[f]='insmod /'+target+' || echo module-'+f.name+'-failed'
    (root/'etc/drivers').write_text('\n'.join(modules.values())+'\n')
    # A2.4 trusted runtime digest
    runtime_hash = P('guest/runtime.sha256').read_text().strip()
    if len(runtime_hash) != 64 or any(
        c not in '0123456789abcdef' for c in runtime_hash
    ):
        raise SystemExit('Invalid A24 runtime digest')

    (root/'etc/runtime.sha256').write_text(runtime_hash+chr(10))
    (root/'opt/runtime').mkdir()

    shutil.copyfile(
        'guest/mate-runtime',
        root/'bin/mate-runtime'
    )
    (root/'bin/mate-runtime').chmod(0o755)

    for app in ('losetup', 'sha256sum', 'chroot'):
        if app not in apps:
            raise SystemExit('Missing runtime applet '+app)


    # A2.4 runtime environment manager
    (root/'bin/mate-runtime-env').write_bytes(
        P('guest/mate-runtime-env').read_bytes()
    )
    (root/'bin/mate-runtime-env').chmod(0o755)


    # A2.4 inference service manager
    (root/'bin/mate-runtime-ai').write_bytes(
        P('guest/mate-runtime-ai').read_bytes()
    )
    (root/'bin/mate-runtime-ai').chmod(0o755)

    # Additional shared libraries and runtime data.
    extra_lib = root/'usr/lib/x86_64-linux-gnu'
    extra_lib.mkdir(parents=True, exist_ok=True)

    patterns = (
        'libbz2.so*', 'libdb-5.3.so*',
        'libffi.so*', 'liblzma.so*',
        'libncursesw.so*', 'libreadline.so*',
        'libsqlite3.so*', 'libssl.so*',
        'libcrypto.so*', 'libtinfo.so*',
        'libuuid.so*', 'libzstd.so*'
    )

    for pattern in patterns:
        matches = sorted(lib.glob(pattern))
        if not matches:
            raise SystemExit('Missing library: ' + pattern)
        for f in matches:
            shutil.copy(f, extra_lib/f.name,
                        follow_symlinks=False)

    providers = lib/'ossl-modules'
    if providers.is_dir():
        shutil.copytree(
            providers, extra_lib/'ossl-modules',
            symlinks=True
        )

    for name in ('zoneinfo', 'terminfo'):
        source_data = dep/'usr/share'/name
        if source_data.exists():
            shutil.copytree(
                source_data,
                root/'usr/share'/name,
                dirs_exist_ok=True,
                symlinks=True
            )

    for name in ('mime.types', 'services', 'protocols', 'inputrc'):
        source_data = dep/'etc'/name
        if source_data.is_file():
            shutil.copyfile(source_data, root/'etc'/name)

    # Independent reasoning core.
    core = root/'opt/reasoning'
    core.mkdir()

    for name in (
        'semantic_board', 'ladder', 'maev',
        'cognitive_vm', 'meaning', 'verification',
        'dialogue', 'learning', 'selftest'
    ):
        shutil.copyfile(
            P('reasoning')/(name+'.py'),
            core/(name+'.py')
        )
        (core/(name+'.py')).chmod(0o644)

    for name in ('deg17d', 'deg17ctl'):
        shutil.copyfile(
            P('reasoning')/(name+'.py'),
            core/(name+'.py')
        )
        (core/(name+'.py')).chmod(0o644)

    shutil.copyfile(
        P('guest/deg17-resident'),
        root/'bin/deg17-resident'
    )
    (root/'bin/deg17-resident').chmod(0o755)

    d17client = root/'bin/d17ctl'
    d17client.write_text(
        '#!/bin/sh\n'
        'exec /bin/python3 -B /opt/reasoning/deg17ctl.py "$@"\n'
    )
    d17client.chmod(0o755)

    launcher = root/'bin/mate-reasoning'
    launcher.write_text('#!/bin/sh\ncase "$1" in\n  selftest) exec /bin/python3 /opt/reasoning/selftest.py ;;\n  *) echo "Usage: mate-reasoning selftest"; exit 2 ;;\nesac\n')
    launcher.chmod(0o755)

    shutil.copyfile(P('guest/catn'), root/'bin/catn')
    (root/'bin/catn').chmod(0o755)

    shutil.copyfile(P('guest/d17'), root/'bin/d17')
    (root/'bin/d17').chmod(0o755)

    for name in ('d17-service', 'mate-start'):
        shutil.copyfile(P('guest')/name, root/'bin'/name)
        (root/'bin'/name).chmod(0o755)

    (root/'etc/profile').write_text(
        'if test "$(id -u)" = 1001; then\n'
        '    /bin/mate-start\n'
        'fi\n'
    )

    files = sorted(root.rglob('*'))
    for f in files:
        os.utime(f,(0,0),follow_symlinks=False)
    archive = run('cpio','-o','-H','newc','--owner=0:0','--reproducible','--quiet',cwd=root,
                  input=''.join(str(f.relative_to(root))+'\n' for f in files).encode(),stdout=subprocess.PIPE)
    atomic_write(
        out/'initrd.gz',
        run('gzip','-n','-9',
            input=archive.stdout,
            stdout=subprocess.PIPE).stdout
    )
    atomic_write(
        out/'linux',
        next((dep/'boot').glob('vmlinuz-*')).read_bytes()
    )
    atomic_write(
        out/'home-id',
        (root/'etc/home-id').read_bytes()
    )
    for file in (out/'linux',out/'initrd.gz'):
        print(digest(file),file,file.stat().st_size)
