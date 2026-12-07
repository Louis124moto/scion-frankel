#!/usr/bin/env python3
# SPDX-License-Identifier: MIT-0
"""Instrument XNU's root pivot down to the individual mount-fixup operations."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: trace-vfs-switch-root.py XNU_SOURCE")

path = Path(sys.argv[1]) / "bsd/vfs/vfs_subr.c"
source = path.read_text()
version_marker = "HAKIOS_VFS_SWITCH_ROOT_TRACE_V3:"
if version_marker in source:
    raise SystemExit(0)

# Replace the previous coarse trace in-place. The XNU source tree is generated
# during CI, so this is safe and leaves the repository's pinned source untouched.
source = "\n".join(
    line for line in source.splitlines()
    if not any(marker in line for marker in (
        "HAKIOS_VFS_SWITCH_ROOT_TRACE:",
        "HAKIOS_VFS_SWITCH_ROOT_TRACE_V2:",
        "HAKIOS_VFS_FIXUP_TRACE:",
    ))
) + "\n"

replacements = [
    (
        """static int
mntonname_fixup_callback(mount_t mp, __unused void *arg)
{
\tint error = 0;

\tif ((strncmp(&mp->mnt_vfsstat.f_mntonname[0], "/", sizeof("/")) == 0) ||
\t    (strncmp(&mp->mnt_vfsstat.f_mntonname[0], "/dev", sizeof("/dev")) == 0)) {
\t\treturn 0;
\t}

\tif ((error = vfs_busy(mp, LK_NOWAIT))) {
\t\tprintf("vfs_busy failed with %d for %s\\n", error, mp->mnt_vfsstat.f_mntonname);
\t\treturn -1;
\t}

\tsize_t pathlen = MAXPATHLEN;
\tif ((error = vn_getpath_ext(mp->mnt_vnodecovered, NULL, mp->mnt_vfsstat.f_mntonname, &pathlen, VN_GETPATH_FSENTER))) {
\t\tprintf("vn_getpath_ext failed with %d for mnt_vnodecovered of %s\\n", error, mp->mnt_vfsstat.f_mntonname);
\t}

\tvfs_unbusy(mp);

\treturn error;
}""",
        """static int
mntonname_fixup_callback(mount_t mp, void *arg)
{
\tint error = 0;

\tif (mp == (mount_t)arg) {
\t\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V3: skip outgoing root mount; its path is already %s\\n",
\t\t    mp->mnt_vfsstat.f_mntonname);
\t\treturn 0;
\t}
\tprintf("HAKIOS_VFS_FIXUP_TRACE: enter %s\\n", mp->mnt_vfsstat.f_mntonname);
\tif ((strncmp(&mp->mnt_vfsstat.f_mntonname[0], "/", sizeof("/")) == 0) ||
\t    (strncmp(&mp->mnt_vfsstat.f_mntonname[0], "/dev", sizeof("/dev")) == 0)) {
\t\tprintf("HAKIOS_VFS_FIXUP_TRACE: skip root/dev %s\\n", mp->mnt_vfsstat.f_mntonname);
\t\treturn 0;
\t}

\tprintf("HAKIOS_VFS_FIXUP_TRACE: before vfs_busy %s\\n", mp->mnt_vfsstat.f_mntonname);
\tif ((error = vfs_busy(mp, LK_NOWAIT))) {
\t\tprintf("vfs_busy failed with %d for %s\\n", error, mp->mnt_vfsstat.f_mntonname);
\t\treturn -1;
\t}
\tprintf("HAKIOS_VFS_FIXUP_TRACE: after vfs_busy %s\\n", mp->mnt_vfsstat.f_mntonname);

\tsize_t pathlen = MAXPATHLEN;
\tprintf("HAKIOS_VFS_FIXUP_TRACE: before vn_getpath_ext %s\\n", mp->mnt_vfsstat.f_mntonname);
\tif ((error = vn_getpath_ext(mp->mnt_vnodecovered, NULL, mp->mnt_vfsstat.f_mntonname, &pathlen, VN_GETPATH_FSENTER))) {
\t\tprintf("vn_getpath_ext failed with %d for mnt_vnodecovered of %s\\n", error, mp->mnt_vfsstat.f_mntonname);
\t}
\tprintf("HAKIOS_VFS_FIXUP_TRACE: after vn_getpath_ext error=%d path=%s\\n", error, mp->mnt_vfsstat.f_mntonname);

\tvfs_unbusy(mp);
\tprintf("HAKIOS_VFS_FIXUP_TRACE: after vfs_unbusy %s\\n", mp->mnt_vfsstat.f_mntonname);

\treturn error;
}""",
        "mntonname callback",
    ),
    (
        """static int
clear_mntk_backs_root_callback(mount_t mp, __unused void *arg)
{
\tlck_rw_lock_exclusive(&mp->mnt_rwlock);
\tmp->mnt_kern_flag &= ~MNTK_BACKS_ROOT;
\tlck_rw_done(&mp->mnt_rwlock);
\treturn VFS_RETURNED;
}""",
        """static int
clear_mntk_backs_root_callback(mount_t mp, __unused void *arg)
{
\tprintf("HAKIOS_VFS_FIXUP_TRACE: clear before lock %s\\n", mp->mnt_vfsstat.f_mntonname);
\tlck_rw_lock_exclusive(&mp->mnt_rwlock);
\tprintf("HAKIOS_VFS_FIXUP_TRACE: clear acquired lock %s\\n", mp->mnt_vfsstat.f_mntonname);
\tmp->mnt_kern_flag &= ~MNTK_BACKS_ROOT;
\tlck_rw_done(&mp->mnt_rwlock);
\tprintf("HAKIOS_VFS_FIXUP_TRACE: clear complete %s\\n", mp->mnt_vfsstat.f_mntonname);
\treturn VFS_RETURNED;
}""",
        "clear-root callback",
    ),
    (
        """\t\tprintf("will preserve mountpoint across pivot: /%s\\n", pmi->pm_path);
\t}

\t/*
\t * --""",
        """\t\tprintf("will preserve mountpoint across pivot: /%s\\n", pmi->pm_path);
\t}
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: prepared mountpoints\\n");

\t/*
\t * --""",
        "prepared mountpoints",
    ),
    (
        """\tfor (size_t i = 0; i < countof(preserved); i++) {
\t\tstruct preserved_mount *pmi = preserved[i];
\t\tif (pmi->pm_rootvnode == NULLVP) {
\t\t\tcontinue;
\t\t}

\t\tpmi->pm_mount = pmi->pm_rootvnode->v_mount;
\t}

\tlck_rw_lock_exclusive(&rootvnode_rw_lock);""",
        """\tfor (size_t i = 0; i < countof(preserved); i++) {
\t\tstruct preserved_mount *pmi = preserved[i];
\t\tif (pmi->pm_rootvnode == NULLVP) {
\t\t\tcontinue;
\t\t}

\t\tpmi->pm_mount = pmi->pm_rootvnode->v_mount;
\t}
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: before rootvnode lock\\n");
\tlck_rw_lock_exclusive(&rootvnode_rw_lock);
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: acquired rootvnode lock\\n");""",
        "rootvnode lock",
    ),
    (
        """\tset_rootvnode(incoming_rootvnode);
\tlck_rw_unlock_exclusive(&rootvnode_rw_lock);""",
        """\tset_rootvnode(incoming_rootvnode);
\tlck_rw_unlock_exclusive(&rootvnode_rw_lock);
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: rootvnode updated\\n");""",
        "rootvnode updated",
    ),
    (
        """\t\tmount_list_unlock();
\t}

\t/*
\t * Fixups across all volumes""",
        """\t\tmount_list_unlock();
\t}
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: mount list updated\\n");

\t/*
\t * Fixups across all volumes""",
        "mount list updated",
    ),
    (
        """\tvfs_iterate(0 /* flags */, mntonname_fixup_callback, NULL);
\tvfs_iterate(0 /* flags */, clear_mntk_backs_root_callback, NULL);""",
        """\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: before mount fixups\\n");
\tvfs_iterate(0 /* flags */, mntonname_fixup_callback, outgoing);
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: mntonname fixups complete\\n");
\tvfs_iterate(0 /* flags */, clear_mntk_backs_root_callback, NULL);
\tprintf("HAKIOS_VFS_SWITCH_ROOT_TRACE_V2: clear-root fixups complete\\n");""",
        "mount fixups",
    ),
]

for old, new, label in replacements:
    count = source.count(old)
    if count != 1:
        raise SystemExit("trace-vfs-switch-root: expected one %s anchor in %s, found %d" % (label, path, count))
    source = source.replace(old, new, 1)

path.write_text(source)
print("trace-vfs-switch-root: instrumented per-mount fixup operations in", path)
