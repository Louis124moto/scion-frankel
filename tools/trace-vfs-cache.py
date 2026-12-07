#!/usr/bin/env python3
# SPDX-License-Identifier: MIT-0
"""Instrument filesystem callbacks used by XNU's vn_getpath_ext path rebuild."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: trace-vfs-cache.py XNU_SOURCE")

path = Path(sys.argv[1]) / "bsd/vfs/vfs_cache.c"
source = path.read_text()
marker = "HAKIOS_VFS_CACHE_TRACE_V1:"
if marker in source:
    raise SystemExit(0)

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

path.write_text(source)
print("trace-vfs-cache: instrumented vnode_getattr and VFS_VGET in", path)
