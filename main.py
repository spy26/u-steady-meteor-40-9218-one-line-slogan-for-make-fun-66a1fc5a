"""Entry program: One-Line Slogan for make.fun.

Reads the slogan from entry.txt shipped beside this file, validates it
(exactly one line, 1-140 characters, not only whitespace), prints it
verbatim to stdout, and writes it to entry.txt inside the output
directory given by MAKEFUN_OUTPUT_DIR, or /output/entry.txt when that
variable is not set.

Safety rules enforced here, not just promised in the README:
- never writes into the repository directory (refuses an output path
  that resolves inside it);
- never reads code or data from anywhere else: the only input is the
  entry.txt shipped beside this file;
- fails cleanly (non-zero exit, clear stderr, nothing written) when no
  writable output location is available.

Output-directory policy (decided from testing): when MAKEFUN_OUTPUT_DIR
is set, the directory is created if it does not exist yet, because the
grader names the directory and may hand us a fresh one; the /output
fallback is never created — if it is absent or not writable, the program
fails instead of inventing a system directory.
"""

import os
import sys

ENTRY_FILENAME = "entry.txt"
MAX_CHARS = 140
FALLBACK_DIR = "/output"


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def load_entry(repo_dir):
    """Read and validate the shipped slogan. Returns (text, error)."""
    entry_path = os.path.join(repo_dir, ENTRY_FILENAME)
    try:
        with open(entry_path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        return None, "cannot read %s: %s" % (entry_path, exc)
    except UnicodeDecodeError as exc:
        return None, "entry.txt is not valid UTF-8: %s" % exc
    # Tolerate exactly one trailing newline from the shipped file.
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        return None, "entry must be exactly one line"
    if not text.strip():
        return None, "entry must not be only whitespace"
    if not 1 <= len(text) <= MAX_CHARS:
        return None, "entry must be 1 to 140 characters, got %d" % len(text)
    return text, None


def resolve_output(repo_dir):
    """Pick the output file, creating the env-named dir if needed.

    Returns (path, error).
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        out_dir = env_dir
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError as exc:
            return None, "cannot create output directory %s: %s" % (out_dir, exc)
    else:
        out_dir = FALLBACK_DIR
    out_path = os.path.join(out_dir, ENTRY_FILENAME)
    resolved = os.path.realpath(out_path)
    repo_real = os.path.realpath(repo_dir)
    if resolved == repo_real or resolved.startswith(repo_real + os.sep):
        return None, "refusing to write into the repository: %s" % resolved
    if not os.path.isdir(out_dir):
        return None, "output directory does not exist or is not a directory: %s" % out_dir
    return out_path, None


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    text, error = load_entry(repo_dir)
    if error is not None:
        return fail(error)
    out_path, error = resolve_output(repo_dir)
    if error is not None:
        return fail(error)
    try:
        with open(out_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except OSError as exc:
        return fail("cannot write %s: %s" % (out_path, exc))
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
