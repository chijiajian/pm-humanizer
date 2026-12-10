"""Build a standalone skill, using canonical docs even on systems without symlinks."""
import argparse
from pathlib import Path
import re
import shutil
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills/pm-humanizer"


def contents(directory):
    result = {}
    for f in sorted(directory.rglob("*")):
        if f.is_symlink():
            raise ValueError(f"独立包不允许软链接 {f}")
        if f.is_file():
            result[f.relative_to(directory).as_posix()] = f.read_bytes()
    return result


def archive(target):
    path = target.with_suffix(".zip")
    with zipfile.ZipFile(path, "x") as z:
        for name, data in contents(target).items():
            info = zipfile.ZipInfo(target.name + "/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    return path


def check(parent, zipped=False, skill=SOURCE.name):
    current = Path(parent) / skill
    with tempfile.TemporaryDirectory() as tmp:
        fresh = build(tmp, skill=skill)
        if current.is_symlink() or contents(current) != contents(fresh):
            raise ValueError("独立目录与源码不一致")
        if zipped:
            with zipfile.ZipFile(current.with_suffix(".zip")) as z:
                expected = {fresh.name + "/" + k: v for k, v in contents(fresh).items()}
                if sorted(z.namelist()) != sorted(expected) or any(
                        z.read(k) != v for k, v in expected.items()):
                    raise ValueError("ZIP 与源码不一致")
    return current


def resources(skill):
    """Map package paths to canonical source files. Never glob local drafts."""
    if skill not in (SOURCE.name, "product-pr-writer"):
        raise ValueError(skill)
    source = SOURCE if skill == SOURCE.name else ROOT / "skills" / skill
    files = {name: source / name for name in ("SKILL.md", "agents/openai.yaml")}
    templates = ["product-pr", "audit"]
    guides = ["writing/chinese-style"]
    guides += ["writing/product-pr/" + name for name in (
        "customer-story", "editorial", "evidence", "examples", "headlines",
        "preview", "principles", "release", "storytelling", "topic-selection", "visuals")]
    if skill == SOURCE.name:
        templates.append("prd")
        guides.append("writing-principles")
        guides += ["writing/" + name for name in (
            "ambiguity", "document-types", "examples", "prd-create", "prd-revise",
            "product-language", "product-pr-draft")]
    for template in templates:
        name = f"assets/templates/{template}.md"
        files[name] = SOURCE / name
    for guide in guides:
        files[f"references/{guide}.md"] = ROOT / "docs" / f"{guide}.md"
    return files


def build(parent, zipped=False, skill=SOURCE.name):
    files = resources(skill)
    parent = Path(parent).resolve()
    target = parent / skill
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"目标已存在，请选择新的输出目录：{target}")
    if zipped and target.with_suffix(".zip").exists():
        raise FileExistsError(target.with_suffix(".zip"))
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        out = Path(tmp) / skill
        for name, src in files.items():
            if src.resolve() != ROOT.resolve() / src.relative_to(ROOT):
                raise ValueError(name)
            dest = out / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        for doc in out.rglob("*.md"):
            for link in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding="utf-8")):
                ref = (doc.parent / link).resolve()
                if not ref.is_relative_to(out.resolve()) or not ref.is_file():
                    raise ValueError(f"{doc}: {link}")
        if zipped:
            archive(out).rename(target.with_suffix(".zip"))
        out.rename(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--zip", action="store_true", help="同时生成或核验 ZIP")
    parser.add_argument("--check", action="store_true", help="在临时目录重建并逐文件核验")
    parser.add_argument("--skill", choices=(SOURCE.name, "product-pr-writer"), default=SOURCE.name)
    args = parser.parse_args()
    print((check if args.check else build)(args.out, args.zip, args.skill))
