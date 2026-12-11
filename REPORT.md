---

# KernelForge: Isolated Operating System File Management System

**Course:** Operating Systems

**University:** Egyptian Chinese University (ECU)

**Project Repository:** `KernelForge — Isolated OS File Management System`

**Date:** December 2026

---

## 1. Team Composition

| # | Student Name | Student ID | Role |
| --- | --- | --- | --- |
| **1** | **Abdulrahman Waleed** | `192400060` | **Team Leader** — System Architecture, Security Jail & Integration |
| **2** | **Omar Waleed** | `192400071` | Core POSIX I/O & Buffered File Transfer |
| **3** | **Moheb Amir** | `192400123` | Atomic Write-and-Replace & Crash Consistency |
| **4** | **Omar Osama** | `192400648` | Concurrency Control & Advisory File Locking |
| **5** | **Mohamed Hesham** | `192400328` | Metadata Inspection (`stat()`) & POSIX Permission Matrix |
| **6** | **Fady Emad** | `192400042` | Red-Team Security Suite & Automated Defense Probes |
| **7** | **Fadwa Taymour** | `192400509` | User-Mode GUI, Syntax Editor & Kernel Trace Visualization |

---

## 2. Executive Summary & Project Overview

**KernelForge** is a sandboxed, user-mode File Management System (FMS) built in Python that interfaces directly with low-level Operating System file descriptors and POSIX system calls (`os.open`, `os.read`, `os.write`, `os.fsync`, `os.close`, `os.stat`, `os.rename`, `os.unlink`, `os.mkdir`, `os.rmdir`, and `os.replace`).

Rather than relying on high-level buffered abstractions, KernelForge explicitly manages file descriptors, access flags, permission bitmasks, crash-safe staging files, and real-time user-to-kernel mode trap logging. All file operations are confined within an isolated virtual root (`/`) mapped to a dedicated sandbox directory (`KernelForge_Root`), protecting the host operating system from accidental modification or path-traversal attacks.

---

## 3. System Architecture

The application follows a strict two-layer separation between **User Space** and the **Simulated Kernel Storage Layer**:

1. **User-Mode Frontend (`main_gui.py`):**
* Implemented using `tkinter` with a custom dark-slate interface, live directory hierarchy tree, breadcrumb navigation, and storage telemetry gauge.
* Visualizes **User Mode (`bit=1`)** to **Kernel Trap (`bit=0`)** transitions in real time whenever system calls execute.
* Includes a built-in **Atomic Text Editor** with line-number gutters, syntax highlighting, and an **Inode / `stat()` Metadata Inspector**.


2. **Sandboxed Kernel Backend (`os_backend.py`):**
* Translates virtual paths (e.g., `/kernel/src/scheduler.py`) into canonical physical paths inside `KernelForge_Root`.
* Executes unbuffered system calls using explicit file descriptors (`fd`) and translates low-level `errno` codes (`EACCES`, `EBUSY`, `ENOENT`, `EEXIST`, `EISDIR`, `ENOTEMPTY`) into structured diagnostics.



---

## 4. Core Operating System Mechanisms

### A. Symlink-Safe Sandbox Jail (`realpath` & `commonpath`)

Every incoming virtual path is normalized and resolved via `os.path.realpath()` before any I/O occurs. The backend verifies that `os.path.commonpath([sandbox_root, candidate]) == sandbox_root`. Any attempt to escape the sandbox using relative traversal (`../../Windows/System32`) or symbolic links is intercepted and blocked with **`PermissionError (EACCES)`**.

### B. Low-Level Descriptor I/O & Overwrite Prevention

* **File Creation:** Uses `os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)` to guarantee atomic creation and prevent silent data clobbering (`EEXIST`) if a target file already exists.
* **Chunked Buffered Copy:** Transfers files in fixed `4096 B` blocks via `os.read()` and `os.write()`, flushing buffers to physical storage with `os.fsync()` before releasing descriptors via `os.close()`.

### C. Crash-Safe Atomic Updates (`Write-and-Replace`)

To prevent partial or corrupted files during unexpected power loss or process crashes, saving a file in the editor follows a three-step atomic commit protocol:

1. Write updated bytes to an isolated hidden staging file (`.kf_tmp_<uuid>.tmp`) opened with `O_CREAT | O_EXCL`.
2. Flush kernel buffers to disk using `os.fsync(fd)` and close the descriptor.
3. Atomically swap the staging file over the target file using `os.replace()`.

### D. Concurrency Control & Advisory Locking

KernelForge maintains a thread-safe `active_locks` registry protected by `threading.Lock()`. When a file is opened in the editor, an advisory lock is acquired. Any concurrent attempt to delete (`unlink()`) or rename/move (`rename()`) that file—or its parent directory—is rejected with **`Concurrency Error (EBUSY)`**.

### E. Metadata Inspection (`stat()`) & Binary Guard

* **Inode & Permissions Matrix:** Queries `os.stat()` to display the file's kernel Inode index, byte allocation, modification timestamp, octal mode (`0o644` / `0o755`), and decoded `OWNER / GROUP / OTHER` `RWX` permission flags.
* **Binary & Size Guards:** Enforces a `512 KB` editor ceiling and inspects the initial `4096 B` block for null bytes (`0x00`), blocking binary executables from corrupting the UTF-8 text editor.

---

## 5. Automated Security Verification (Red-Team Suite)

The interface includes a built-in **`Security Tests`** suite that executes four automated adversarial probes against the backend:

| Security Probe | Attack Vector | Kernel Defense Mechanism | Expected Result |
| --- | --- | --- | --- |
| **1. Path Traversal** | `../../Windows/System32/...` | `realpath()` + `commonpath()` jail | Blocked (`EACCES`) |
| **2. Silent Overwrite** | `open()` on existing filename | `O_CREAT | O_EXCL` exclusive flag | Blocked (`EEXIST`) |
| **3. Binary Injection** | ELF header with `0x00` bytes | First-4KB null-byte inspection | Rejected (`0x00 Guard`) |
| **4. Race Deletion** | `unlink()` on active editor file | Thread-safe `active_locks` registry | Blocked (`EBUSY`) |

---

## 6. Execution Instructions

1. Ensure **Python 3.8+** is installed (uses only Python standard libraries: `os`, `errno`, `stat`, `threading`, `tkinter`).
2. *(Optional)* Populate the sandbox with sample OS source files, configs, and logs:
```bash
python seed_sandbox.py

```


3. Launch the KernelForge GUI:
```bash
python main_gui.py

```



---