# Active Directory ACL abuse analysis

Contents: 1 Scope · 2 Dangerous permissions · 3 Method · 4 MITRE mapping · 5 Output

## 1. Scope
Authorized engagements only, against Domain Controllers you have explicit permission to query. Uses the `ldap3` Python library (or equivalent) to connect and read security descriptors — this is a read-only reconnaissance technique, not an exploitation one.

## 2. Dangerous permissions to flag
GenericAll (full control over the target object), WriteDACL (can modify permissions on the object), WriteOwner (can take ownership), GenericWrite (can modify object attributes) — especially any of these granted to a non-administrative principal.

## 3. Method
Connect to the Domain Controller over LDAP; query objects along with their security descriptors; convert binary descriptors to SDDL; resolve SIDs to readable principal names; flag any dangerous permission held by a non-admin trustee. This is the same class of path BloodHound maps — the goal is finding privilege-escalation chains before an attacker does.

## 4. MITRE ATT&CK mapping
T1098 (Account Manipulation), T1484.001 (Domain Policy Modification), T1222.001 (File and Directory Permissions Modification).

## 5. Output
A structured report: affected objects, the non-privileged trustee holding excessive permission, the specific right granted, and remediation guidance (typically: remove the grant, or move the legitimate need to a dedicated, audited admin group).
