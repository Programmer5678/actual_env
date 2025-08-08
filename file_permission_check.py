import argparse
from contextlib import contextmanager
import sys
import win32security
import ntsecuritycon as con

# Bitmask for write-related permissions only
write_only_mask = (
    con.FILE_WRITE_DATA |
    con.FILE_WRITE_ATTRIBUTES |
    con.FILE_WRITE_EA
)

def add_deny_write_ace(sd, everyone_sid):
    """
    Pure function: returns a NEW SECURITY_DESCRIPTOR based on `sd` with
    a Deny Write ACE added for the 'Everyone' group.
    Does NOT modify the original security descriptor in place.

    Parameters:
    - sd: original SECURITY_DESCRIPTOR object
    - everyone_sid: SID object representing the Everyone group

    Returns:
    - new SECURITY_DESCRIPTOR with deny-write ACE added
    """
    # Get current DACL (Discretionary ACL) from the security descriptor
    dacl = sd.GetSecurityDescriptorDacl()
    if dacl is None:
        # If no DACL, create an empty ACL to start with
        dacl = win32security.ACL()

    # Add an Access Denied ACE to block write permissions for Everyone
    dacl.AddAccessDeniedAce(win32security.ACL_REVISION, write_only_mask, everyone_sid)

    # Create a new security descriptor to hold updated info
    new_sd = win32security.SECURITY_DESCRIPTOR()
    # Preserve owner and group from original security descriptor
    new_sd.SetSecurityDescriptorOwner(sd.GetSecurityDescriptorOwner(), False)
    new_sd.SetSecurityDescriptorGroup(sd.GetSecurityDescriptorGroup(), False)
    # Set the new DACL with the deny ACE included
    new_sd.SetSecurityDescriptorDacl(1, dacl, 0)

    return new_sd

def remove_first_deny_write_ace(sd, everyone_sid):
    """
    Pure function: returns a NEW SECURITY_DESCRIPTOR based on `sd` with
    the first ACE removed if it matches a deny-write ACE for Everyone.
    Raises an Exception if the first ACE doesn't match.

    Parameters:
    - sd: original SECURITY_DESCRIPTOR object
    - everyone_sid: SID object representing the Everyone group

    Returns:
    - new SECURITY_DESCRIPTOR with the first deny-write ACE removed

    Raises:
    - Exception if no DACL or ACEs, or if first ACE doesn't match criteria
    """
    dacl = sd.GetSecurityDescriptorDacl()
    if dacl is None or dacl.GetAceCount() == 0:
        raise Exception("DACL is missing or empty")

    # Get first ACE details
    ace = dacl.GetAce(0)
    ace_type = ace[0][0]  # ACE type
    ace_mask = ace[1]     # Access mask (permissions)
    ace_sid = ace[2]      # SID the ACE applies to

    # Check if first ACE is a deny-write ACE for Everyone
    if not (ace_type == win32security.ACCESS_DENIED_ACE_TYPE and
            ace_sid == everyone_sid and
            (ace_mask & write_only_mask)):
        raise Exception("First ACE is not a deny-write ACE for Everyone")

    # Remove the first ACE
    dacl.DeleteAce(0)

    # Create a new security descriptor preserving owner/group and updated DACL
    new_sd = win32security.SECURITY_DESCRIPTOR()
    new_sd.SetSecurityDescriptorOwner(sd.GetSecurityDescriptorOwner(), False)
    new_sd.SetSecurityDescriptorGroup(sd.GetSecurityDescriptorGroup(), False)
    new_sd.SetSecurityDescriptorDacl(1, dacl, 0)

    return new_sd

def deny_write_to_everyone(filename):
    """
    Wrapper function to add deny-write ACE for Everyone on given file.
    Reads current security descriptor, modifies it, and writes it back.
    """
    everyone_sid, _, _ = win32security.LookupAccountName(None, "Everyone")
    # Read current security descriptor from the file (DACL only)
    sd = win32security.GetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION)

    # Get updated security descriptor with deny ACE added
    new_sd = add_deny_write_ace(sd, everyone_sid)

    # Apply new security descriptor to file
    win32security.SetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION, new_sd)
    print(f"Write access denied to Everyone on '{filename}'")

def remove_first_ace_if_deny_write_everyone(filename):
    """
    Wrapper function to remove the first deny-write ACE for Everyone from given file.
    Reads current security descriptor, modifies it, and writes it back.
    """
    everyone_sid, _, _ = win32security.LookupAccountName(None, "Everyone")
    # Read current security descriptor from the file (DACL only)
    sd = win32security.GetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION)

    # Get updated security descriptor with first deny-write ACE removed
    new_sd = remove_first_deny_write_ace(sd, everyone_sid)

    # Apply new security descriptor to file
    win32security.SetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION, new_sd)
    print(f"Removed the first deny-write ACE for Everyone from '{filename}'")

@contextmanager
def sim_lock_file(file):

    try:
        deny_write_to_everyone( file )

    except Exception as e:
        raise Exception( f"Failed to modify ACL. ") from e
    
    try:
        yield

    finally:
        try:
            remove_first_ace_if_deny_write_everyone( file )
        except Exception as e:
            raise Exception("Failed to remove deny-write ACE.") from e


    


def main():
    parser = argparse.ArgumentParser(description="Temporarily deny write access for Everyone on a file.")
    parser.add_argument("file", help="Path to the target file")
    args = parser.parse_args()

    with sim_lock_file(args.file):
        input("Deny-write is active. Press Enter to remove deny-write and exit...")


main()
