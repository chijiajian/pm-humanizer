"""Check the Git index against the explicit public distribution list."""
import subprocess

from build import ROOT, resources

LINKS = {
    "skills/pm-humanizer/references/writing": "../../../docs/writing",
    "skills/pm-humanizer/references/writing-principles.md": "../../../docs/writing-principles.md",
    "skills/product-pr-writer/references/writing": "../../../docs/writing",
    "skills/product-pr-writer/assets/templates": "../../pm-humanizer/assets/templates",
}


def public_files():
    paths = {"LICENSE", "README.md", ".gitignore", ".github/workflows/check.yml",
             "scripts/build.py", "scripts/check_public.py", "tests/test_distribution.py"}
    for skill in ("pm-humanizer", "product-pr-writer"):
        paths.update(p.relative_to(ROOT).as_posix() for p in resources(skill).values())
    return paths | LINKS.keys()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode()


if __name__ == "__main__":
    entries = git("ls-files", "--stage", "-z").split("\0")
    modes = {line.split("\t", 1)[1]: line.split()[0] for line in entries if line}
    diff = public_files() ^ modes.keys()
    if diff:
        raise SystemExit(f"公开文件清单与 Git 索引不一致 {sorted(diff)}")
    for path, mode in modes.items():
        if path in LINKS:
            if mode != "120000" or git("show", ":" + path) != LINKS[path]:
                raise SystemExit(f"软链接目标不符 {path}")
        elif mode not in ("100644", "100755"):
            raise SystemExit(f"需要普通文件 {path}")
    print(f"公开文件清单一致，共 {len(modes)} 项")
