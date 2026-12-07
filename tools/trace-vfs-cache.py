# SPDX-License-Identifier: MIT-0
"""Instrument filesystem callbacks used by XNU's vn_getpath_ext path rebuild."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: trace-vfs-cache.py XNU_SOURCE")

path = Path(sys.argv[1]) / "bsd/vfs/vfs_cache.c"
source = path.read_text()

# V1 distinguishes a filesystem getattr from its parent-vnode lookup.
if "HAKIOS_VFS_CACHE_TRACE_V1:" not in source:
    getattr_anchor = "\t\t\tret = vnode_getattr(vp, &va, ctx);"
    getattr_trace = """\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V1: before vnode_getattr mount=%s vnode=%p vid=%u parent=%p path_from_id=%u hardlink=%u\\n",
\t\t\t    vp->v_mount->mnt_vfsstat.f_fstypename, vp, (unsigned int)vp->v_id, vp->v_parent,
\t\t\t    (vp->v_mount->mnt_kern_flag & MNTK_PATH_FROM_ID) != 0, (unsigned int)fixhardlink);
\t\t\tret = vnode_getattr(vp, &va, ctx);
\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V1: after vnode_getattr error=%d parentid=%llu supported=%u\\n",
\t\t\t    ret, (unsigned long long)va.va_parentid, VATTR_IS_SUPPORTED(&va, va_parentid));"""
    if source.count(getattr_anchor) != 1:
        raise SystemExit("trace-vfs-cache: expected one vnode_getattr anchor in %s, found %d" %
                         (path, source.count(getattr_anchor)))
    source = source.replace(getattr_anchor, getattr_trace, 1)

    vget_anchor = """\t\t\tif ((ret = VFS_VGET(vp->v_mount, (ino64_t)va.va_parentid, &dvp, ctx))) {
\t\t\t\tgoto out;
\t\t\t}"""
    vget_trace = """\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V1: before VFS_VGET mount=%s parentid=%llu\\n",
\t\t\t    vp->v_mount->mnt_vfsstat.f_fstypename, (unsigned long long)va.va_parentid);
\t\t\tif ((ret = VFS_VGET(vp->v_mount, (ino64_t)va.va_parentid, &dvp, ctx))) {
\t\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V1: after VFS_VGET error=%d\\n", ret);
\t\t\t\tgoto out;
\t\t\t}
\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V1: after VFS_VGET parent=%p\\n", dvp);"""
    if source.count(vget_anchor) != 1:
        raise SystemExit("trace-vfs-cache: expected one VFS_VGET anchor in %s, found %d" %
                         (path, source.count(vget_anchor)))
    source = source.replace(vget_anchor, vget_trace, 1)

# V2 determines whether path reconstruction blocks before the filesystem callbacks.
if "HAKIOS_VFS_CACHE_TRACE_V2:" not in source:
    start = source.index("int\nbuild_path_with_parent(")
    end = source.index("\nint\nbuild_path(", start)
    function = source[start:end]

    entry_anchor = "\tint  ret = 0;\n\tint  fixhardlink;\n\n\tif (first_vp == NULLVP) {"
    entry_trace = """\tint  ret = 0;
\tint  fixhardlink;

\tprintf("HAKIOS_VFS_CACHE_TRACE_V2: enter first=%p parent=%p buflen=%d flags=0x%x root=%p\\n",
\t    first_vp, parent_vp, buflen, flags, rootvnode);
\tif (first_vp == NULLVP) {"""
    if function.count(entry_anchor) != 1:
        raise SystemExit("trace-vfs-cache: expected one build_path entry anchor, found %d" %
                         function.count(entry_anchor))
    function = function.replace(entry_anchor, entry_trace, 1)

    lock_anchor = "NAME_CACHE_LOCK_SHARED();\n\n#if CONFIG_FIRMLINKS"
    lock_trace = """printf("HAKIOS_VFS_CACHE_TRACE_V2: before initial name-cache lock vnode=%p\\n", vp);
\tNAME_CACHE_LOCK_SHARED();
\tprintf("HAKIOS_VFS_CACHE_TRACE_V2: acquired initial name-cache lock vnode=%p parent=%p mount=%p flags=0x%x mountflags=0x%x name=%s\\n",
\t    vp, vp->v_parent, vp->v_mount, vp->v_flag,
\t    vp->v_mount ? vp->v_mount->mnt_kern_flag : 0, vp->v_name ? vp->v_name : "(null)");

#if CONFIG_FIRMLINKS"""
    if function.count(lock_anchor) != 1:
        raise SystemExit("trace-vfs-cache: expected one initial name-cache lock anchor, found %d" %
                         function.count(lock_anchor))
    function = function.replace(lock_anchor, lock_trace, 1)

    get_anchor = """if (vnode_getwithvid(vp, vid)) {
\t\t\t\t\tvnode_drop(vp);
\t\t\t\t\tgoto again;
\t\t\t\t}
\t\t\t\tvp_with_iocount = vp;"""
    get_trace = """printf("HAKIOS_VFS_CACHE_TRACE_V2: before vnode_getwithvid vnode=%p vid=%d\\n", vp, vid);
\t\t\t\tif (vnode_getwithvid(vp, vid)) {
\t\t\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V2: vnode_getwithvid failed vnode=%p\\n", vp);
\t\t\t\t\tvnode_drop(vp);
\t\t\t\t\tgoto again;
\t\t\t\t}
\t\t\t\tprintf("HAKIOS_VFS_CACHE_TRACE_V2: vnode_getwithvid acquired vnode=%p\\n", vp);
\t\t\t\tvp_with_iocount = vp;"""
    if function.count(get_anchor) != 2:
        raise SystemExit("trace-vfs-cache: expected two vnode_getwithvid anchors, found %d" %
                         function.count(get_anchor))
    function = function.replace(get_anchor, get_trace)
    source = source[:start] + function + source[end:]

path.write_text(source)
print("trace-vfs-cache: instrumented entry, name-cache locking, vnode acquisition and filesystem callbacks in", path)
