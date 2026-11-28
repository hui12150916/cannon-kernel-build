#!/usr/bin/env python3
"""Fix rejected hunks of susfs4ksu 10_enable_susfs_for_ksu.patch on KernelSU v0.9.5."""
import os, sys

BASE = os.path.dirname(os.path.abspath(__file__))

p = "kernel/core_hook.c"
s = open(p).read()
s = s.replace("void escape_to_root(void)", "void ksu_escape_to_root(void)")
s = s.replace("setup_selinux(profile->selinux_domain);", "ksu_setup_selinux(profile->selinux_domain);")
open(p, "w").write(s)

p = "kernel/selinux/selinux.c"
s = open(p).read()
if "susfs_is_current_zygote_domain" not in s:
    block = open(os.path.join(BASE, "susfs_selinux_block.txt")).read()
    anchor = '#define DEVPTS_DOMAIN "u:object_r:devpts:s0"'
    if anchor not in s:
        print("selinux anchor not found", file=sys.stderr)
        sys.exit(1)
    s = s.replace(anchor, block + "\n\n" + anchor, 1)
    open(p, "w").write(s)
print("susfs ksu fixes applied")
