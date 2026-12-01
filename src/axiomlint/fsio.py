"""Portable no-follow binary file opening for trusted local inputs.

POSIX uses O_NOFOLLOW/O_NONBLOCK. Windows has neither, so the final path
component is checked with lstat for symlinks and reparse points before a
binary-mode open, and the opened handle is compared with that lstat identity.
Exclusive creation rejects any existing final name, including a dangling link,
before creating.
This narrows but does not eliminate a same-user race; parents must be trusted.
"""

import errno
import os
import stat
from pathlib import Path

_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_NONBLOCK = getattr(os, "O_NONBLOCK", 0)
_BINARY = getattr(os, "O_BINARY", 0)
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


def _reject_final_link(path: Path) -> os.stat_result | None:
    if _NOFOLLOW:
        return None
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & _REPARSE:
        raise OSError(errno.ELOOP, "Final path component is a link or reparse point", str(path))
    return info


def open_read_nofollow(path: Path, *, require_regular_before_open: bool = False) -> int:
    """Return a binary read descriptor; reject a final symlink on every platform.

    Without O_NONBLOCK (Windows), a nonregular object is rejected before opening
    with ValueError when ``require_regular_before_open`` is set.
    """
    info = _reject_final_link(path)
    if info is not None and require_regular_before_open and not stat.S_ISREG(info.st_mode):
        raise ValueError("Only regular files are accepted")
    fd = os.open(path, os.O_RDONLY | _NOFOLLOW | _NONBLOCK | _BINARY)
    if info is not None:
        opened = os.fstat(fd)
        if (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino):
            os.close(fd)
            raise OSError(errno.ESTALE, "File changed between check and open", str(path))
    return fd


def create_exclusive_nofollow(path: Path, mode: int) -> int:
    """Create-exclusive binary write descriptor that never writes through a link.

    Any existing final name, including a dangling symlink or reparse point, is
    rejected with FileExistsError before the create. This matters on Windows:
    without O_NOFOLLOW, O_CREAT|O_EXCL on a dangling symlink creates the link's
    target. POSIX additionally refuses it in the kernel via O_EXCL/O_NOFOLLOW.
    On Windows a same-user race between the lstat and the create remains.
    """
    try:
        os.lstat(path)
    except FileNotFoundError:
        pass
    else:
        raise FileExistsError(errno.EEXIST, "Name already exists; links are never followed", str(path))
    return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW | _BINARY, mode)
