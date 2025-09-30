from contextlib import contextmanager
import msvcrt
import portalocker
from typing import NamedTuple, IO



# def add_modify_password_in_place(xlsx_path, modify_password):
#     excel = win32.gencache.EnsureDispatch('Excel.Application')
#     excel.DisplayAlerts = False

#     wb = excel.Workbooks.Open(xlsx_path, ReadOnly=False, IgnoreReadOnlyRecommended=True)
#     print("ReadOnly property after open:", wb.ReadOnly)
#     wb.SaveAs(xlsx_path,
#               Password='',
#               WriteResPassword=modify_password,
#               ReadOnlyRecommended=True)
#     wb.Close()
#     excel.Quit()

# def remove_modify_password_and_readonly(xlsx_path, modify_password):
    
#     excel = win32.gencache.EnsureDispatch('Excel.Application')
#     excel.DisplayAlerts = False

#     wb = excel.Workbooks.Open(xlsx_path, ReadOnly=False, WriteResPassword=modify_password, IgnoreReadOnlyRecommended=True)
#     print("ReadOnly property after open:", wb.ReadOnly)
#     wb.SaveAs(xlsx_path,
#               Password='',          # No open password
#               WriteResPassword='',  # Remove modify/write-reservation password
#               ReadOnlyRecommended=False)  # Disable read-only recommended
#     wb.Close()
#     excel.Quit()


# @contextmanager
# def sim_lock_file(xlsx_path):

#     password =  "joebiden123"

#     add_modify_password_in_place(xlsx_path, password)

#     try:
#         yield
#     finally: 
#         remove_modify_password_and_readonly(xlsx_path, password)















# import argparse
# from contextlib import contextmanager
# import sys
# import win32security
# import win32api
# import ntsecuritycon as con









# class AceInfo:
#     def __init__(self, ace_type, access_mask, sid):
#         self.ace_type = ace_type
#         self.access_mask = access_mask
#         self.sid = sid

#     def __repr__(self):
#         return f"<AceInfo type={self.ace_type} mask=0x{self.access_mask:X} sid={self.sid}>"

#     def __eq__(self, other):
#         if not isinstance(other, AceInfo):
#             return NotImplemented
#         return (
#             self.ace_type == other.ace_type and
#             self.access_mask == other.access_mask and
#             self.sid.GetBinaryForm() == other.sid.GetBinaryForm()
#         )

#     @classmethod
#     def from_dacl_first_ace(cls, dacl):
#         """
#         Creates an AceInfo instance from the first ACE in a given DACL.
        
#         Parameters:
#           - dacl: a win32security.ACL object
        
#         Returns:
#           - AceInfo instance for the first ACE in the DACL
        
#         Raises:
#           - IndexError if DACL has no ACEs
#         """
#         ace = dacl.GetAce(0)  # Returns a tuple
#         # ace tuple format for common ACEs: (ace_type, ace_flags, access_mask, sid)
#         ace_type = ace[0]
#         access_mask = ace[2]
#         sid = ace[3]
#         return cls(ace_type, access_mask, sid)




# # def add_ace_top_priority(dacl, ace_info):
# #     if ace_info.ace_type == win32security.ACCESS_DENIED_ACE_TYPE:
# #         dacl.AddAccessDeniedAce(win32security.ACL_REVISION, ace_info.access_mask, ace_info.sid)
# #     elif ace_info.ace_type == win32security.ACCESS_ALLOWED_ACE_TYPE:
# #         dacl.AddAccessAllowedAce(win32security.ACL_REVISION, ace_info.access_mask, ace_info.sid)
# #     else:
# #         raise ValueError(f"Unsupported ACE type: {ace_info.ace_type}")


# import win32security
# import win32con



# # Mapping ACE types to SDDL characters
# _ACE_TYPE_TO_SDDL = {
#     win32security.ACCESS_ALLOWED_ACE_TYPE: "A",
#     win32security.ACCESS_DENIED_ACE_TYPE: "D",
# }

# def _ace_to_sddl_fragment(ace_type, access_mask, sid):
#     t = _ACE_TYPE_TO_SDDL.get(ace_type, "A")  # default to allow if unknown
#     sid_str = win32security.ConvertSidToStringSid(sid)
#     return f"({t};;0x{access_mask:X};;;{sid_str})"


# def get_dacl_sddl_fragments(sd):
#     """
#     Extracts all ACEs from the DACL of the given SECURITY_DESCRIPTOR
#     as a list of SDDL fragments (strings).
#     """
#     fragments = []
#     dacl = sd.GetSecurityDescriptorDacl()
#     if dacl:
#         for i in range(dacl.GetAceCount()):
#             raw = dacl.GetAce(i)
#             try:
#                 if len(raw) == 3 and isinstance(raw[0], (tuple, list)):
#                     hdr = raw[0]
#                     ace_type = hdr[0]
#                     access_mask = raw[1]
#                     sid = raw[2]
#                 elif len(raw) == 4:
#                     ace_type, _, access_mask, sid = raw
#                 else:
#                     continue
#             except Exception:
#                 continue
#             fragments.append(_ace_to_sddl_fragment(ace_type, access_mask, sid))
#     return fragments


# def add_ace_top_priority(sd, ace_info):
#     """
#     Adds an ACE at the top of the DACL in the SECURITY_DESCRIPTOR `sd`
#     by rebuilding the DACL from SDDL with the new ACE fragment prepended.
#     Modifies the SECURITY_DESCRIPTOR in place.
#     """
#     existing_fragments = get_dacl_sddl_fragments(sd)
#     new_frag = _ace_to_sddl_fragment(ace_info.ace_type, ace_info.access_mask, ace_info.sid)

#     # print("old sddl: \n", "D:" + "".join(existing_fragments))

#     all_fragments = [new_frag] + existing_fragments
#     new_sddl = "D:" + "".join(all_fragments)

#     new_sd = win32security.ConvertStringSecurityDescriptorToSecurityDescriptor(
#         new_sddl, win32security.SDDL_REVISION_1
#     )
#     new_dacl = new_sd.GetSecurityDescriptorDacl()
#     sd.SetSecurityDescriptorDacl(1, new_dacl, 0)










# def pretty_print_dacl(dacl, label="DACL"):
#     print(f"{label} (ACE count: {dacl.GetAceCount()}):")
#     for i in range(dacl.GetAceCount()):
#         ace = dacl.GetAce(i)
#         ace_type = ace[0]
#         access_mask = ace[1]
#         sid = ace[2]
#         sid_str = win32security.ConvertSidToStringSid(sid)
#         ace_type_str = {
#             win32security.ACCESS_ALLOWED_ACE_TYPE: "ALLOW",
#             win32security.ACCESS_DENIED_ACE_TYPE: "DENY"
#         }.get(ace_type, f"TYPE_{ace_type}")
#         print(f"  ACE {i}: {ace_type_str} - Mask=0x{access_mask:X} - SID={sid_str}")
#     print()




# # def add_ace_top_priority(dacl, ace_info):
# #     """
# #     Adds an ACE at the top of the DACL preserving the order of existing ACEs,
# #     with the new ACE inserted exactly at index 0 regardless of deny/allow type.
# #     This requires rebuilding the ACL entries manually.
# #     """
# #     # Get existing ACEs
# #     ace_count = dacl.GetAceCount()
# #     existing_aces = [dacl.GetAce(i) for i in range(ace_count)]

# #     # Create new ACL
# #     new_dacl = win32security.ACL()

# #     # Insert the new ACE at the very beginning
# #     if ace_info.ace_type == win32security.ACCESS_DENIED_ACE_TYPE:
# #         new_dacl.AddAccessDeniedAce(win32security.ACL_REVISION, ace_info.access_mask, ace_info.sid)
# #     elif ace_info.ace_type == win32security.ACCESS_ALLOWED_ACE_TYPE:
# #         new_dacl.AddAccessAllowedAce(win32security.ACL_REVISION, ace_info.access_mask, ace_info.sid)
# #     else:
# #         raise ValueError(f"Unsupported ACE type: {ace_info.ace_type}")

# #     # Re-add old ACEs in original order after the new ACE
# #     for ace in existing_aces:
# #         ace_type = ace[0]
# #         access_mask = ace[1]
# #         sid = ace[2]
# #         if ace_type == win32security.ACCESS_DENIED_ACE_TYPE:
# #             new_dacl.AddAccessDeniedAce(win32security.ACL_REVISION, access_mask, sid)
# #         elif ace_type == win32security.ACCESS_ALLOWED_ACE_TYPE:
# #             new_dacl.AddAccessAllowedAce(win32security.ACL_REVISION, access_mask, sid)
# #         else:
# #             # handle other ACE types or skip
# #             pass

# #     pretty_print_dacl(dacl)
# #     print("vs.")
# #     pretty_print_dacl(new_dacl)

# #     # Now replace the original dacl's internal structure with new one
# #     # Unfortunately, pywin32 ACL object doesn't support direct replacement,
# #     # so you will have to use this new_dacl instead going forward.
# #     # Return it for caller to set.
# #     return new_dacl


# def remove_ace_top_priority(dacl):
#     if dacl.GetAceCount() == 0:
#         raise IndexError("No ACEs to remove")
#     dacl.DeleteAce(0)



# def remove_ace_top_priority(dacl):
#     dacl.DeleteAce(0)


# # Bitmask for write-related permissions only
# write_only_mask = (
#     con.FILE_WRITE_DATA |
#     con.FILE_WRITE_ATTRIBUTES |
#     con.FILE_WRITE_EA
# )


# # Get SIDs
# everyone_sid, _, _ = win32security.LookupAccountName(None, "Everyone")

# current_user_name = win32api.GetUserNameEx(win32api.NameSamCompatible)
# current_user_sid, _, _ = win32security.LookupAccountName(None, current_user_name)

# # Create the AceInfo constants

# # 1. Deny write to Everyone
# ACE_DENY_WRITE_EVERYONE = AceInfo(
#     ace_type=win32security.ACCESS_DENIED_ACE_TYPE,
#     access_mask=write_only_mask,
#     sid=everyone_sid
# )

# # 2. Allow write to current user
# ACE_ALLOW_WRITE_CURRENT_USER = AceInfo(
#     ace_type=win32security.ACCESS_ALLOWED_ACE_TYPE,
#     access_mask=write_only_mask,
#     sid=current_user_sid
# )

# # 3. Deny delete to current user
# ACE_DENY_DELETE_CURRENT_USER = AceInfo(
#     ace_type=win32security.ACCESS_DENIED_ACE_TYPE,
#     access_mask=con.DELETE | con.SYNCHRONIZE,
#     sid=current_user_sid
# )

# # ACE_DENY_DELETE_CURRENT_USER = AceInfo(
# #     ace_type=win32security.ACCESS_DENIED_ACE_TYPE,
# #     access_mask=con.GENERIC_READ,
# #     sid=current_user_sid
# # )

# ACES = [ ACE_DENY_WRITE_EVERYONE, ACE_ALLOW_WRITE_CURRENT_USER, ACE_DENY_DELETE_CURRENT_USER ]

# # ACES = [ ACE_DENY_DELETE_CURRENT_USER,ACE_DENY_DELETE_CURRENT_USER, ACE_DENY_DELETE_CURRENT_USER  ]


# def add_aces_to_file_top_priority(filepath):
#     sd = win32security.GetFileSecurity(filepath, win32security.DACL_SECURITY_INFORMATION)
#     dacl = sd.GetSecurityDescriptorDacl()
#     if dacl is None:
#         dacl = win32security.ACL()

#     for ace in ACES:
#         add_ace_top_priority(sd, ace)

#         # dacl = add_ace_top_priority(dacl, ace)

#     # sd.SetSecurityDescriptorDacl(1, dacl, 0)
#     win32security.SetFileSecurity(filepath, win32security.DACL_SECURITY_INFORMATION, sd)

#     print("End: \n", 
#     get_dacl_sddl_fragments(win32security.GetFileSecurity(filepath, win32security.DACL_SECURITY_INFORMATION)))


# def remove_top_3_aces_from_file(filepath):
#     sd = win32security.GetFileSecurity(filepath, win32security.DACL_SECURITY_INFORMATION)
#     dacl = sd.GetSecurityDescriptorDacl()
#     if dacl is None:
#         raise IndexError("DACL is empty, no ACEs to remove")

#     for _ in range(3):
#         if dacl.GetAceCount() == 0:
#             raise IndexError("Less than 3 ACEs present, cannot remove more")
#         remove_ace_top_priority(dacl)

#     sd.SetSecurityDescriptorDacl(1, dacl, 0)
#     win32security.SetFileSecurity(filepath, win32security.DACL_SECURITY_INFORMATION, sd)




# # def add_deny_write_ace(sd, everyone_sid):
# #     """
# #     Pure function: returns a NEW SECURITY_DESCRIPTOR based on `sd` with
# #     a Deny Write ACE added for the 'Everyone' group.
# #     Does NOT modify the original security descriptor in place.

# #     Parameters:
# #     - sd: original SECURITY_DESCRIPTOR object
# #     - everyone_sid: SID object representing the Everyone group

# #     Returns:
# #     - new SECURITY_DESCRIPTOR with deny-write ACE added
# #     """
# #     # Get current DACL (Discretionary ACL) from the security descriptor
# #     dacl = sd.GetSecurityDescriptorDacl()
# #     if dacl is None:
# #         # If no DACL, create an empty ACL to start with
# #         dacl = win32security.ACL()

# #     # Add an Access Denied ACE to block write permissions for Everyone
# #     dacl.AddAccessDeniedAce(win32security.ACL_REVISION, write_only_mask, everyone_sid)

# #     # Create a new security descriptor to hold updated info
# #     new_sd = win32security.SECURITY_DESCRIPTOR()
# #     # Preserve owner and group from original security descriptor
# #     new_sd.SetSecurityDescriptorOwner(sd.GetSecurityDescriptorOwner(), False)
# #     new_sd.SetSecurityDescriptorGroup(sd.GetSecurityDescriptorGroup(), False)
# #     # Set the new DACL with the deny ACE included
# #     new_sd.SetSecurityDescriptorDacl(1, dacl, 0)

# #     return new_sd

# # def remove_first_deny_write_ace(sd, everyone_sid):
# #     """
# #     Pure function: returns a NEW SECURITY_DESCRIPTOR based on `sd` with
# #     the first ACE removed if it matches a deny-write ACE for Everyone.
# #     Raises an Exception if the first ACE doesn't match.

# #     Parameters:
# #     - sd: original SECURITY_DESCRIPTOR object
# #     - everyone_sid: SID object representing the Everyone group

# #     Returns:
# #     - new SECURITY_DESCRIPTOR with the first deny-write ACE removed

# #     Raises:
# #     - Exception if no DACL or ACEs, or if first ACE doesn't match criteria
# #     """
# #     dacl = sd.GetSecurityDescriptorDacl()
# #     if dacl is None or dacl.GetAceCount() == 0:
# #         raise Exception("DACL is missing or empty")

# #     # Get first ACE details
# #     ace = dacl.GetAce(0)
# #     ace_type = ace[0][0]  # ACE type
# #     ace_mask = ace[1]     # Access mask (permissions)
# #     ace_sid = ace[2]      # SID the ACE applies to

# #     # Check if first ACE is a deny-write ACE for Everyone
# #     if not (ace_type == win32security.ACCESS_DENIED_ACE_TYPE and
# #             ace_sid == everyone_sid and
# #             (ace_mask & write_only_mask)):
# #         raise Exception("First ACE is not a deny-write ACE for Everyone")

# #     # Remove the first ACE
# #     dacl.DeleteAce(0)

# #     # Create a new security descriptor preserving owner/group and updated DACL
# #     new_sd = win32security.SECURITY_DESCRIPTOR()
# #     new_sd.SetSecurityDescriptorOwner(sd.GetSecurityDescriptorOwner(), False)
# #     new_sd.SetSecurityDescriptorGroup(sd.GetSecurityDescriptorGroup(), False)
# #     new_sd.SetSecurityDescriptorDacl(1, dacl, 0)

# #     return new_sd

# # def deny_write_to_everyone(filename):
# #     """
# #     Wrapper function to add deny-write ACE for Everyone on given file.
# #     Reads current security descriptor, modifies it, and writes it back.
# #     """
# #     everyone_sid, _, _ = win32security.LookupAccountName(None, "Everyone")
# #     # Read current security descriptor from the file (DACL only)
# #     sd = win32security.GetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION)

# #     # Get updated security descriptor with deny ACE added
# #     new_sd = add_deny_write_ace(sd, everyone_sid)

# #     # Apply new security descriptor to file
# #     win32security.SetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION, new_sd)
# #     print(f"Write access denied to Everyone on '{filename}'")

# # def remove_first_ace_if_deny_write_everyone(filename):
# #     """
# #     Wrapper function to remove the first deny-write ACE for Everyone from given file.
# #     Reads current security descriptor, modifies it, and writes it back.
# #     """
# #     everyone_sid, _, _ = win32security.LookupAccountName(None, "Everyone")
# #     # Read current security descriptor from the file (DACL only)
# #     sd = win32security.GetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION)

# #     # Get updated security descriptor with first deny-write ACE removed
# #     new_sd = remove_first_deny_write_ace(sd, everyone_sid)

# #     # Apply new security descriptor to file
# #     win32security.SetFileSecurity(filename, win32security.DACL_SECURITY_INFORMATION, new_sd)
# #     print(f"Removed the first deny-write ACE for Everyone from '{filename}'")


# @contextmanager
# def sim_lock_file(file):

#     try:
#         add_aces_to_file_top_priority( file )

#     except Exception as e:
#         raise Exception( f"Failed to modify ACL. ") from e
    
#     try:
#         yield

#     finally:
#         try:
#             remove_top_3_aces_from_file( file )
#         except Exception as e:
#             raise Exception("Failed to remove deny-write ACE.") from e



# import argparse

# def main():


#     parser = argparse.ArgumentParser(description="Test ACL lock/unlock on a file using sim_lock_file context manager")
#     parser.add_argument("filepath", help="File path to lock/unlock")
#     args = parser.parse_args()

#     with sim_lock_file(args.filepath):
#         print(f"File '{args.filepath}' is now locked (ACEs added).")
#         input("Press Enter to unlock and exit...")

#     print(f"File '{args.filepath}' is now unlocked (ACEs removed).")

# # main()








# @contextmanager

# def sim_lock_file(xlsx_path):

#     os.rename(xlsx_path, xlsx_path+"_lock")

#     yield 


class LockedFile(NamedTuple):
    path: str
    handle: IO

@contextmanager
def sim_lock_file(filepath):

<<<<<<< HEAD

    with open(filepath, "rb+") as f:
        portalocker.lock(f, portalocker.LOCK_EX)
        yield LockedFile(path=filepath, handle=f)
        portalocker.unlock(f)
=======
    yield

    # with open(filepath, "r+") as f:
    #     portalocker.lock(f, portalocker.LOCK_EX)
    #     yield
    #     portalocker.unlock(f)
>>>>>>> master

def is_file_locked(filepath):

    open(filepath, "r") # this should trigger exception is file is unreadable

    try:

        with open(filepath, "r+") as f:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            # try to lock a byte. this function raises error if file is locked already 
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1) # unlock byte if locked
        return False
    except OSError:
        return True
    



        