#!/usr/bin/env python3
"""Pre-insert get_cred_rcu() with atomic_long_t (4.14 cred->usage) so KSU Makefile skips its atomic_t version."""
import sys
p = "kernel/include/linux/cred.h"
s = open(p).read()
if "get_cred_rcu" in s:
    print("get_cred_rcu already present, skip")
    sys.exit(0)
anchor = "static inline void put_cred(const struct cred *_cred)"
if anchor not in s:
    print("anchor not found", file=sys.stderr)
    sys.exit(1)
code = '''static inline const struct cred *get_cred_rcu(const struct cred *cred)
{
	struct cred *nonconst_cred = (struct cred *) cred;
	if (!cred)
		return NULL;
	if (!atomic_long_inc_not_zero(&nonconst_cred->usage))
		return NULL;
	validate_creds(cred);
	return cred;
}

'''
s = s.replace(anchor, code + anchor, 1)
open(p, "w").write(s)
print("inserted get_cred_rcu")
