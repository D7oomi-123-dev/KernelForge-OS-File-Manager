from os_backend import OSFileManagerBackend


def populate_sandbox():
    backend = OSFileManagerBackend()

    # 1. Create realistic OS directory hierarchy
    directories = [
        "/kernel/src",
        "/etc",
        "/logs",
        "/docs",
        "/home/abdulrahman",
    ]
    for d in directories:
        backend.create_directory(d)

    # 2. Populate files with realistic code, configs, and logs
    files = {
        "/kernel/src/scheduler.py": '''# KernelForge Round-Robin Process Scheduler
class ProcessControlBlock:
    def __init__(self, pid, priority=1, burst_time=10):
        self.pid = pid
        self.priority = priority
        self.burst_time = burst_time
        self.state = "READY"

def dispatch_next(ready_queue, quantum=4):
    if not ready_queue:
        return None
    proc = ready_queue.pop(0)
    proc.state = "RUNNING"
    executed = min(proc.burst_time, quantum)
    proc.burst_time -= executed
    return proc
''',
        "/kernel/src/memory_manager.c": '''#include <stdio.h>
#define PAGE_SIZE 4096
#define MAX_FRAMES 256

// Virtual-to-Physical Page Table Lookup
int translate_address(int virtual_addr) {
    int page_number = virtual_addr / PAGE_SIZE;
    int offset = virtual_addr % PAGE_SIZE;
    if (page_number >= MAX_FRAMES) {
        return -1; // Segmentation Fault
    }
    return (page_number * PAGE_SIZE) + offset;
}
''',
        "/etc/system.conf": '''# KernelForge OS Sandbox Configuration
KERNEL_VERSION=1.0.4-isolated
SANDBOX_ROOT=/
SYMLINK_ESCAPE_GUARD=ENABLED
ATOMIC_WRITE_FSYNC=TRUE
MAX_EDITOR_BUFFER_KB=512
DEFAULT_FILE_MODE=0644
DEFAULT_DIR_MODE=0755
''',
        "/logs/kernel_boot.log": '''[00:00:01.004] [BOOT] Mounting isolated virtual root '/' via realpath()
[00:00:01.019] [VFS] Inode table initialized successfully
[00:00:01.042] [LOCK] Advisory file locking subsystem active
[00:00:01.088] [SEC] Path traversal & symlink jail protection: ARMED
[00:00:01.115] [GUI] User-mode interface attached (bit=1)
''',
        "/docs/project_overview.md": '''# KernelForge // Isolated File Management System

## Core Security & OS Mechanisms
1. **Symlink-Safe Jail (`realpath`)**: Prevents `../` directory traversal escapes.
2. **Low-Level POSIX I/O**: Uses `os.open()`, `O_CREAT | O_EXCL`, `os.read()`, `os.write()`, and `os.fsync()`.
3. **Crash-Safe Atomic Updates**: Writes to a temporary staging file before calling `os.replace()`.
4. **Concurrency Control**: Advisory lock registry blocks deletion or renaming of open files (`EBUSY`).

## OS Team (7 Members)
- Abdulrahman Waleed (Team Leader) - 192400060
- Omar Waleed - 192400071
- Moheb Amir - 192400123
- Omar Osama - 192400648
- Mohamed Hesham - 192400328
- Fady Emad - 192400042
- Fadwa Taymour - 192400509
''',
        "/home/abdulrahman/demo_checklist.txt": '''Presentation Demo Steps:
1. Show Hierarchy Sidebar & Storage Telemetry Gauge.
2. Inspect file metadata (Inode, Size, RWX Permission Matrix).
3. Open scheduler.py in Atomic Editor & test Atomic Save.
4. Try deleting/renaming a locked file to trigger EBUSY protection.
5. Test path traversal block using '../../Windows' in Edit Path.
''',
    }

    for vpath, content in files.items():
        ok, msg = backend.create_file(vpath, content)
        print(msg)


if __name__ == "__main__":
    populate_sandbox()
    print("\nDone! Launch main_gui.py to view the populated sandbox.")