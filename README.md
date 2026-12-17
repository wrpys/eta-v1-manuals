# ETA 1.0 用户手册

ETA 1.0 产品线的用户文档项目。正式原稿为 Git 中的 Markdown，飞书作为可视化编辑和客户在线阅读入口，最终向客户交付 PDF 与飞书阅读版。

## 当前状态

首期以 **EtaTrade 用户使用手册** 验证整套体系。Git → PDF → 发布 Tag → GitHub Release 链路已验证通过（内容为模拟数据）。

## 手册目录

| 手册 | 目录 | 状态 |
| --- | --- | --- |
| EtaTrade 用户使用手册 | `books/etatrade/` | 编写中 |
| EtaSwift 用户使用手册 | `books/etaswift/` | 规划中 |
| 管理后台用户使用手册 | `books/eta-admin/` | 觀劃中 |

## 目录结构

| 目录 | 用途 |
| --- | --- |
| `books/` | 各手册原稿，一本手册一个目录 |
| `shared/` | 产品线内公共内容：术语、风险提示 |
| `templates/` | 章节模板、封面、打印样式 |
| `guides/` | 内部维护规范 |
| `scripts/` | 构建、检查及飞书转换工具 |
| `publishing/` | 发布配置与发布记录 |
| `tests/` | 文档生成和转换测试 |
| `build/` | 本地生成文件，不入库 |

## 快速开始

1. 阅读根目录 `AGENTS.md` 了解 AI Agent 协作约定。
2. 写作前阅读 `guides/writing.md` 和 `guides/screenshots.md`。
3. 新章节加入 `books/<手册>/book.yaml` 的 `chapters` 列表后才会被构建。

## 构建与发布

```text
python scripts/check.py                            # 检查章节、图片、编码、术语
python scripts/build.py books/etatrade             # 生成 build/etatrade/etatrade.pdf
python scripts/build.py books/etatrade --edition customers/customer-a   # 客户特定版
```

发布记录见 `publishing/releases.yaml`，Tag 规则见 `guides/publishing.md`。

## 飞书双入口

```text
python scripts/feishu-push.py <章节路径>              # Git → 飞书：新建飞书工作稿
python scripts/feishu-push.py <章节路径> --update     # Git → 飞书：覆盖已有文档（先 pull！）
python scripts/feishu-pull.py <章节路径>              # 飞书 → Git：收稿
python scripts/feishu-pull.py --all                   # 收稿所有已映射章节
```

映射关系在 `publishing/feishu-map.yaml`。详细操作步骤见 `guides/editing.md`。

依赖：Pandoc 3.x、Python 3 + PyYAML、Microsoft Edge、Node.js + lark-cli（`npm install -g @larksuite/cli`）。

## 相关项目

功能核实依据：`etac`、`eta`、`eta-quote`（研发、协议、部署文档）和 `eta-sail-doc`（架构设计）。本项目只引用，不依赖其 Git 子模块。
