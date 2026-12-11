import os
import errno
import uuid
import threading
import stat as stat_module
from datetime import datetime


MAX_EDITOR_BYTES = 512 * 1024  # 512 KB safe limit for built-in text editor


class OSFileManagerBackend:
    """
    Production-grade Sandboxed Backend for KernelForge FMS.
    Features:
    - Realpath Symlink-safe Sandbox Jail
    - Atomic Write-and-Replace with fsync()
    - Thread-safe Concurrency Locks & Active File Registry
    - Binary & Large File Guards
    - Built-in Red-Team Security Audit Probes
    """

    def __init__(self, sandbox_folder_name="KernelForge_Root"):
        self._log_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self.logs = []
        self.active_locks = set()

        base_dir = os.path.dirname(os.path.realpath(__file__))
        raw_sandbox = os.path.join(base_dir, sandbox_folder_name)

        if not os.path.exists(raw_sandbox):
            os.mkdir(raw_sandbox, 0o755)
            self._log("mkdir()", "Initialized isolated virtual root '/'")

        self.sandbox_root = os.path.realpath(raw_sandbox)

    def _log(self, syscall_name, details=""):
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        with self._log_lock:
            self.logs.append(f"[{timestamp}] [TRAP -> KERNEL] {syscall_name} | {details}")

    def _log_security(self, details):
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        with self._log_lock:
            self.logs.append(f"[{timestamp}] [PROTECTION BLOCK] {details}")

    def pop_logs(self):
        with self._log_lock:
            current = list(self.logs)
            self.logs.clear()
        return current

    # ---------------------------------------------------------
    # CONCURRENCY & ADVISORY LOCKING
    # ---------------------------------------------------------
    def acquire_file_lock(self, vpath):
        with self._state_lock:
            if vpath in self.active_locks:
                return False
            self.active_locks.add(vpath)
            return True

    def release_file_lock(self, vpath):
        with self._state_lock:
            self.active_locks.discard(vpath)

    def is_path_locked(self, vpath):
        with self._state_lock:
            for locked in self.active_locks:
                if locked == vpath or locked.startswith(vpath.rstrip("/") + "/"):
                    return True
            return False

    # ---------------------------------------------------------
    # SYMLINK-SAFE PATH RESOLUTION (realpath)
    # ---------------------------------------------------------
    def resolve_safe_path(self, virtual_path):
        if not virtual_path or virtual_path.strip() == "":
            clean_rel = ""
        else:
            normalized = virtual_path.replace("\\", "/").lstrip("/")
            clean_rel = os.path.normpath(normalized)
            if clean_rel == ".":
                clean_rel = ""

        joined = os.path.join(self.sandbox_root, clean_rel)
        candidate = os.path.realpath(joined)

        if os.path.commonpath([self.sandbox_root, candidate]) != self.sandbox_root:
            self._log_security(f"Blocked symlink/traversal escape: '{virtual_path}'")
            raise PermissionError(
                errno.EACCES,
                "Security Violation: Path escapes isolated root '/'."
            )

        return candidate

    def to_virtual_path(self, physical_path):
        real_phys = os.path.realpath(physical_path)
        rel = os.path.relpath(real_phys, self.sandbox_root)
        return "/" if rel == "." else "/" + rel.replace("\\", "/")

    def _translate_os_error(self, err):
        if isinstance(err, PermissionError) or getattr(err, "errno", None) in (errno.EACCES, errno.EPERM):
            return f"Protection Error (EACCES): {err.strerror or 'Access denied.'}"
        if getattr(err, "errno", None) == errno.EBUSY:
            return "Concurrency Error (EBUSY): File is currently open or locked by another operation."
        if isinstance(err, FileNotFoundError) or getattr(err, "errno", None) == errno.ENOENT:
            return "OS Error (ENOENT): Path or file not found in virtual root."
        if isinstance(err, FileExistsError) or getattr(err, "errno", None) == errno.EEXIST:
            return "OS Error (EEXIST): Target already exists. Overwrite prevented."
        if isinstance(err, IsADirectoryError) or getattr(err, "errno", None) == errno.EISDIR:
            return "OS Error (EISDIR): Target is a directory, expected a file."
        if isinstance(err, NotADirectoryError) or getattr(err, "errno", None) == errno.ENOTDIR:
            return "OS Error (ENOTDIR): Invalid directory path."
        if getattr(err, "errno", None) == errno.ENOTEMPTY:
            return "OS Error (ENOTEMPTY): Directory is not empty."
        return f"OS Kernel Error: {str(err)}"

    def list_directory(self, virtual_dir):
        real_dir = self.resolve_safe_path(virtual_dir)
        entries = sorted(
            os.listdir(real_dir),
            key=lambda x: (not os.path.isdir(os.path.join(real_dir, x)), x.lower())
        )
        items = []
        for name in entries:
            if name.startswith(".kf_tmp_") or name.startswith(".kf_sec_"):
                continue
            full_path = os.path.join(real_dir, name)
            try:
                st = os.stat(full_path)
                is_dir = stat_module.S_ISDIR(st.st_mode)
                item_type = "Folder" if is_dir else (os.path.splitext(name)[1] or "File")
                size_str = "-" if is_dir else f"{st.st_size:,}"
                mod_str = datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
                items.append((name, item_type, size_str, mod_str))
            except OSError:
                continue
        return items

    # 1. CREATION: open() with O_CREAT | O_EXCL, and mkdir()
    def create_file(self, virtual_file_path, initial_content=""):
        fd = None
        try:
            real_path = self.resolve_safe_path(virtual_file_path)
            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
            self._log("open()", f"vpath='{virtual_file_path}', flags=O_CREAT|O_EXCL|O_WRONLY, mode=0644")
            fd = os.open(real_path, flags, 0o644)

            if initial_content:
                data = initial_content.encode("utf-8")
                bytes_written = os.write(fd, data)
                os.fsync(fd)
                self._log("write()+fsync()", f"fd={fd}, bytes={bytes_written}")

            return True, f"File created: {virtual_file_path}"
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)
        finally:
            if fd is not None:
                os.close(fd)
                self._log("close()", f"fd={fd}")

    def create_directory(self, virtual_dir_path):
        try:
            real_target = self.resolve_safe_path(virtual_dir_path)
            if os.path.exists(real_target):
                raise FileExistsError(errno.EEXIST, "Directory already exists", virtual_dir_path)

            rel_path = os.path.relpath(real_target, self.sandbox_root)
            parts = rel_path.split(os.sep)

            current_real = self.sandbox_root
            for part in parts:
                current_real = os.path.join(current_real, part)
                if not os.path.exists(current_real):
                    v_sub = self.to_virtual_path(current_real)
                    self._log("mkdir()", f"vpath='{v_sub}', mode=0755")
                    os.mkdir(current_real, 0o755)

            return True, f"Directory created: {virtual_dir_path}"
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)

    # 2. DELETION: Lock-aware unlink() & recursive rmdir()
    def delete_path(self, virtual_target_path):
        try:
            real_target = self.resolve_safe_path(virtual_target_path)
            if real_target == self.sandbox_root:
                raise PermissionError(errno.EACCES, "Cannot delete the root '/' directory.")
            if self.is_path_locked(virtual_target_path):
                raise OSError(errno.EBUSY, "Target is currently open in editor or locked.")

            self._log("stat()", f"Inspecting vpath='{virtual_target_path}'")
            st = os.stat(real_target)

            if stat_module.S_ISDIR(st.st_mode):
                self._delete_directory_recursive(real_target)
                return True, f"Directory deleted: {virtual_target_path}"
            else:
                self._log("unlink()", f"vpath='{virtual_target_path}'")
                os.unlink(real_target)
                return True, f"File unlinked: {virtual_target_path}"
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)

    def _delete_directory_recursive(self, real_dir_path):
        for entry in os.listdir(real_dir_path):
            full_path = os.path.join(real_dir_path, entry)
            st = os.lstat(full_path)
            if stat_module.S_ISDIR(st.st_mode) and not stat_module.S_ISLNK(st.st_mode):
                self._delete_directory_recursive(full_path)
            else:
                self._log("unlink()", f"vpath='{self.to_virtual_path(full_path)}'")
                os.unlink(full_path)

        self._log("rmdir()", f"vpath='{self.to_virtual_path(real_dir_path)}'")
        os.rmdir(real_dir_path)

    # 3. BUFFERED COPYING
    def copy_path(self, virtual_src, virtual_dst, buffer_size=4096):
        try:
            real_src = self.resolve_safe_path(virtual_src)
            real_dst = self.resolve_safe_path(virtual_dst)

            if os.path.exists(real_dst):
                raise FileExistsError(errno.EEXIST, "Destination already exists", virtual_dst)

            st = os.stat(real_src)
            if stat_module.S_ISDIR(st.st_mode):
                self._copy_directory_recursive(real_src, real_dst, buffer_size)
                return True, f"Directory cloned to: {virtual_dst}"
            else:
                self._copy_file_buffered(real_src, real_dst, buffer_size)
                return True, f"File copied ({buffer_size}B chunks)."
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)

    def _copy_file_buffered(self, real_src, real_dst, buffer_size):
        src_fd = None
        dst_fd = None
        try:
            self._log("open()", f"src='{self.to_virtual_path(real_src)}', flags=O_RDONLY")
            src_fd = os.open(real_src, os.O_RDONLY)

            self._log("open()", f"dst='{self.to_virtual_path(real_dst)}', flags=O_CREAT|O_EXCL|O_WRONLY")
            dst_fd = os.open(real_dst, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)

            total_bytes = 0
            chunks = 0
            while True:
                chunk = os.read(src_fd, buffer_size)
                if not chunk:
                    break
                os.write(dst_fd, chunk)
                total_bytes += len(chunk)
                chunks += 1

            os.fsync(dst_fd)
            self._log("read()/write()+fsync()", f"Transferred {total_bytes} bytes in {chunks} chunk(s)")
        finally:
            if src_fd is not None:
                os.close(src_fd)
                self._log("close()", f"src_fd={src_fd}")
            if dst_fd is not None:
                os.close(dst_fd)
                self._log("close()", f"dst_fd={dst_fd}")

    def _copy_directory_recursive(self, real_src_dir, real_dst_dir, buffer_size):
        self._log("mkdir()", f"vpath='{self.to_virtual_path(real_dst_dir)}'")
        os.mkdir(real_dst_dir, 0o755)
        for entry in os.listdir(real_src_dir):
            s_item = os.path.join(real_src_dir, entry)
            d_item = os.path.join(real_dst_dir, entry)
            if os.path.isdir(s_item):
                self._copy_directory_recursive(s_item, d_item, buffer_size)
            else:
                self._copy_file_buffered(s_item, d_item, buffer_size)

    # 4. MOVING & RENAMING: Lock-aware rename()
    def move_or_rename(self, virtual_old, virtual_new):
        try:
            real_old = self.resolve_safe_path(virtual_old)
            real_new = self.resolve_safe_path(virtual_new)

            if real_old == self.sandbox_root:
                raise PermissionError(errno.EACCES, "Cannot move or rename root '/'.")
            if self.is_path_locked(virtual_old):
                raise OSError(errno.EBUSY, "Cannot move/rename a file currently open in editor.")
            if os.path.exists(real_new):
                raise FileExistsError(errno.EEXIST, "Target name already exists", virtual_new)

            self._log("rename()", f"old='{virtual_old}' -> new='{virtual_new}'")
            os.rename(real_old, real_new)
            return True, f"Moved/Renamed to: {virtual_new}"
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)

    # 5. METADATA INSPECTION: stat()
    def inspect_metadata(self, virtual_target):
        try:
            real_target = self.resolve_safe_path(virtual_target)
            self._log("stat()", f"Querying attributes for vpath='{virtual_target}'")
            st = os.stat(real_target)

            is_dir = stat_module.S_ISDIR(st.st_mode)
            _, ext = os.path.splitext(real_target)
            file_type = "Directory" if is_dir else (f"File ({ext})" if ext else "File (No Ext)")
            lock_state = "LOCKED (In Editor)" if self.is_path_locked(virtual_target) else "Unlocked"

            metadata = {
                "Name": "/" if virtual_target == "/" else os.path.basename(real_target),
                "Virtual Path": virtual_target,
                "Lock Status": lock_state,
                "Type": file_type,
                "Size (Bytes)": f"{st.st_size:,} B",
                "Permissions": oct(stat_module.S_IMODE(st.st_mode)),
                "Inode Index": str(st.st_ino),
                "Last Modified": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            }
            return True, metadata
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)

    # 6. SAFE READ (Size Limit + Binary Null-Byte Detection)
    def read_file_content(self, virtual_file_path):
        fd = None
        try:
            real_path = self.resolve_safe_path(virtual_file_path)
            st = os.stat(real_path)
            if stat_module.S_ISDIR(st.st_mode):
                raise IsADirectoryError(errno.EISDIR, "Cannot read directory as text.", virtual_file_path)

            if st.st_size > MAX_EDITOR_BYTES:
                msg = f"File too large for editor ({st.st_size:,} B > {MAX_EDITOR_BYTES:,} B limit)."
                self._log_security(msg)
                return False, msg

            self._log("open()", f"vpath='{virtual_file_path}', flags=O_RDONLY")
            fd = os.open(real_path, os.O_RDONLY)

            first_chunk = os.read(fd, 4096)
            if b"\x00" in first_chunk:
                msg = "Binary file detected (null bytes found). Text editing blocked."
                self._log_security(msg)
                return False, msg

            chunks = [first_chunk]
            while True:
                chunk = os.read(fd, 4096)
                if not chunk:
                    break
                chunks.append(chunk)

            raw_bytes = b"".join(chunks)
            self._log("read()", f"fd={fd}, bytes={len(raw_bytes)}")
            return True, raw_bytes.decode("utf-8", errors="replace")
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)
        finally:
            if fd is not None:
                os.close(fd)
                self._log("close()", f"fd={fd}")

    # 7. ATOMIC WRITE-AND-REPLACE (Crash-Safe Update)
    def atomic_update_file(self, virtual_file_path, new_content):
        fd = None
        temp_real_path = None
        try:
            real_target = self.resolve_safe_path(virtual_file_path)
            if not os.path.exists(real_target):
                raise FileNotFoundError(errno.ENOENT, "File does not exist.", virtual_file_path)

            parent_dir = os.path.dirname(real_target)
            temp_name = f".kf_tmp_{uuid.uuid4().hex[:8]}.tmp"
            temp_real_path = os.path.join(parent_dir, temp_name)

            flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
            self._log("open(TEMP)", f"Creating atomic staging file '{temp_name}'")
            fd = os.open(temp_real_path, flags, 0o644)

            data = new_content.encode("utf-8")
            written = os.write(fd, data)
            os.fsync(fd)
            self._log("write()+fsync()", f"fd={fd}, flushed {written} bytes to disk")

            os.close(fd)
            fd = None
            self._log("close()", "temp_fd closed")

            os.replace(temp_real_path, real_target)
            temp_real_path = None
            self._log("replace() [ATOMIC]", f"Swapped staged file -> '{virtual_file_path}'")

            return True, f"Atomically saved {written} bytes to {virtual_file_path}"
        except OSError as e:
            self._log("ERROR", self._translate_os_error(e))
            return False, self._translate_os_error(e)
        finally:
            if fd is not None:
                os.close(fd)
            if temp_real_path and os.path.exists(temp_real_path):
                try:
                    os.unlink(temp_real_path)
                except OSError:
                    pass

    # 8. RED-TEAM SECURITY SUITE (Automated Kernel Defense Verification)
    def run_security_probe(self, probe_type):
        """
        Executes real attack simulations against the kernel backend to verify
        isolation, O_EXCL overwrite guards, binary null-byte filtering, and EBUSY locks.
        """
        if probe_type == "traversal":
            attack_path = "../../Windows/System32/drivers/etc/hosts"
            self._log("RED-TEAM PROBE", f"Simulating Path Traversal -> '{attack_path}'")
            try:
                self.resolve_safe_path(attack_path)
                return False, "VULNERABILITY: Traversal path was not blocked!"
            except PermissionError:
                return (
                    True,
                    "[PASS] Path Traversal Neutralized (EACCES)\n"
                    f"• Vector: '{attack_path}'\n"
                    "• Defense: os.path.realpath() + commonpath() sandbox jail blocked host escape.",
                )

        if probe_type == "overwrite":
            probe_vpath = f"/.kf_sec_{uuid.uuid4().hex[:6]}.txt"
            real_probe = self.resolve_safe_path(probe_vpath)
            self._log("RED-TEAM PROBE", f"Simulating Clobber/Overwrite Attack on '{probe_vpath}'")
            try:
                fd = os.open(real_probe, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                os.write(fd, b"CRITICAL_SYSTEM_DATA")
                os.close(fd)

                ok, _ = self.create_file(probe_vpath, "MALICIOUS_PAYLOAD")
                if not ok:
                    return (
                        True,
                        "[PASS] Silent Overwrite Blocked (EEXIST)\n"
                        "• Vector: open(O_CREAT | O_EXCL | O_WRONLY) on existing target\n"
                        "• Defense: Kernel atomic creation flag prevented data clobbering.",
                    )
                return False, "VULNERABILITY: Existing file was overwritten!"
            finally:
                if os.path.exists(real_probe):
                    os.unlink(real_probe)

        if probe_type == "binary":
            probe_vpath = f"/.kf_sec_{uuid.uuid4().hex[:6]}.bin"
            real_probe = self.resolve_safe_path(probe_vpath)
            self._log("RED-TEAM PROBE", f"Simulating Binary/Null-Byte Injection on '{probe_vpath}'")
            try:
                fd = os.open(real_probe, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                os.write(fd, b"\x7fELF\x02\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00")
                os.close(fd)

                ok, _ = self.read_file_content(probe_vpath)
                if not ok:
                    return (
                        True,
                        "[PASS] Binary Payload Rejected (0x00 Guard)\n"
                        "• Vector: ELF binary header containing null bytes injected into text reader\n"
                        "• Defense: First-4KB null-byte inspection aborted read before UTF-8 decode.",
                    )
                return False, "VULNERABILITY: Binary payload bypassed text guard!"
            finally:
                if os.path.exists(real_probe):
                    os.unlink(real_probe)

        if probe_type == "concurrency":
            probe_vpath = f"/.kf_sec_{uuid.uuid4().hex[:6]}.lock"
            real_probe = self.resolve_safe_path(probe_vpath)
            self._log("RED-TEAM PROBE", f"Simulating Race Condition Unlink on locked '{probe_vpath}'")
            try:
                fd = os.open(real_probe, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                os.write(fd, b"ACTIVE_SESSION")
                os.close(fd)

                self.acquire_file_lock(probe_vpath)
                ok, _ = self.delete_path(probe_vpath)
                self.release_file_lock(probe_vpath)

                if not ok:
                    return (
                        True,
                        "[PASS] Race Deletion Blocked (EBUSY)\n"
                        "• Vector: Concurrent unlink() call while file holds active advisory lock\n"
                        "• Defense: Thread-safe lock registry returned EBUSY and preserved file.",
                    )
                return False, "VULNERABILITY: Locked file was unlinked!"
            finally:
                self.release_file_lock(probe_vpath)
                if os.path.exists(real_probe):
                    os.unlink(real_probe)

        return False, "Unknown security probe."