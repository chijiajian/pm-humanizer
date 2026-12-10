# pm-humanizer

两个独立的中文写作 Skill。产品负责人或 BMAD 负责业务判断，写作时保留交付材料中的事实、条件和未决项。无需安装 BMAD。

| 入口 | 适用任务 |
| --- | --- |
| `$pm-humanizer` | 起草或修订 PRD，润色专业中文。显式指定时兼容产品稿。 |
| `$product-pr-writer` | 起草或改写产品发布稿、前瞻、客户案例和技术解读，可交付图文 HTML。 |

## 0.3.4 编辑偏好

默认按[产品稿编辑偏好](docs/writing/product-pr/editorial.md)组织标题与正文。配置项说明可选方式，操作步骤写清对象，故障处置交代现象和措施。章节标题要覆盖下属内容。用户指定的原标题和修改范围优先。

可以直接告诉 Skill 你的习惯，也可以指定本地文件。每个人使用自己的文件，无需修改安装包。

> 请用 $product-pr-writer 根据附件写产品发布稿。使用我指定的 profiles/mine.local.md 中的编辑偏好，内部核对记录另交。

个人文件可按“适用稿型、标题、惯用术语、正文、保留项”组织。只写文风约定，避免保存客户原文与身份信息。偏好仅在指定任务生效，不自动查找或写回文件，不改变事实、可用阶段和授权。

## 构建与安装

使用 Python 3.9+，无需第三方依赖。在仓库根目录执行下列命令，可只构建所需的包。

```sh
python3 scripts/build.py --zip
python3 scripts/build.py --check --zip
python3 scripts/build.py --skill product-pr-writer --zip
python3 scripts/build.py --skill product-pr-writer --check --zip
python3 -m unittest discover -s tests -v
```

把 `dist/` 下所需 Skill 的完整目录复制到宿主的技能目录，或解压对应 ZIP。源目录含开发用相对软链接，跨机器使用构建产物。构建默认拒绝覆盖已有输出，重新构建时可给构建与核验命令同时指定相同的 `--out` 新目录。

## 写作规范

- [专业中文写作](docs/writing-principles.md)
- [起草 PRD](docs/writing/prd-create.md) 和 [修订 PRD](docs/writing/prd-revise.md)
- [产品稿写作](docs/writing/product-pr/principles.md) 和 [标题指南](docs/writing/product-pr/headlines.md)

## 数据边界

个人偏好放在本地 `profiles/` 或仓库外。评测材料、原稿、盲评答案、来源索引和生成稿不随项目分发。公开包使用通用规则和虚构的教学示例。构建按清单取文件，发布前核对暂存内容和 ZIP。自动化检查验证打包和隔离，不能证明写作效果。

采用 [Apache License 2.0](LICENSE)。
