#!/usr/bin/env python3
# SPDX-License-Identifier: MIT-0
"""Temporarily instrument XNU's root pivot to locate the QEMU filevol hang."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: trace-vfs-switch-root.py XNU_SOURCE")

path = Path(sys.argv[1]) / "bsd/vfs/vfs_subr.c"
source = path.read_text()
marker = "HAKIOS_VFS_SWITCH_ROOT_TRACE:"
if marker in source:
    raise SystemExit(0)

replacements = [
    (
        "\t\tprintf(\"will preserve mountpoint across pivot: /%s\\n\", pmi->pm_path);\n\t}\n\n\t/*\n\t * --",
        "\t\tprintf(\"will preserve mountpoint across pivot: /%s\\n\", pmi->pm_path);\n\t}\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: prepared mountpoints\\n\");\n\n\t/*\n\t * --",
        "prepared mountpoints",
    ),
    (
        "\tfor (size_t i = 0; i < countof(preserved); i++) {\n\t\tstruct preserved_mount *pmi = preserved[i];\n\t\tif (pmi->pm_rootvnode == NULLVP) {\n\t\t\tcontinue;\n\t\t}\n\n\t\tpmi->pm_mount = pmi->pm_rootvnode->v_mount;\n\t}\n\n\tlck_rw_lock_exclusive(&rootvnode_rw_lock);",
        "\tfor (size_t i = 0; i < countof(preserved); i++) {\n\t\tstruct preserved_mount *pmi = preserved[i];\n\t\tif (pmi->pm_rootvnode == NULLVP) {\n\t\t\tcontinue;\n\t\t}\n\n\t\tpmi->pm_mount = pmi->pm_rootvnode->v_mount;\n\t}\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: before rootvnode lock\\n\");\n\tlck_rw_lock_exclusive(&rootvnode_rw_lock);\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: acquired rootvnode lock\\n\");",
        "rootvnode lock",
    ),
    (
        "\tset_rootvnode(incoming_rootvnode);\n\tlck_rw_unlock_exclusive(&rootvnode_rw_lock);",
        "\tset_rootvnode(incoming_rootvnode);\n\tlck_rw_unlock_exclusive(&rootvnode_rw_lock);\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: rootvnode updated\\n\");",
        "rootvnode updated",
    ),
    (
        "\t\tmount_list_unlock();\n\t}\n\n\t/*\n\t * Fixups across all volumes",
        "\t\tmount_list_unlock();\n\t}\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: mount list updated\\n\");\n\n\t/*\n\t * Fixups across all volumes",
        "mount list updated",
    ),
    (
        "\tvfs_iterate(0 /* flags */, mntonname_fixup_callback, NULL);\n\tvfs_iterate(0 /* flags */, clear_mntk_backs_root_callback, NULL);",
        "\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: before mount fixups\\n\");\n\tvfs_iterate(0 /* flags */, mntonname_fixup_callback, NULL);\n\tvfs_iterate(0 /* flags */, clear_mntk_backs_root_callback, NULL);\n\tprintf(\"HAKIOS_VFS_SWITCH_ROOT_TRACE: mount fixups complete\\n\");",
        "mount fixups",
    ),
]

for old, new, label in replacements:
    count = source.count(old)
    if count != 1:
        raise SystemExit("trace-vfs-switch-root: expected one %s anchor in %s, found %d" % (label, path, count))
    source = source.replace(old, new, 1)

path.write_text(source)
print("trace-vfs-switch-root: instrumented", path)
