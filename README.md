# ETA 1.0 用户手册

ETA 1.0 产品线的用户文档项目。正式原稿为 Git 中的 Markdown，飞书作为可视化编辑和客户在线阅读入口，最终向客户交付 PDF 与飞书阅读版。

## 当前状态

首期以 **EtaTrade 用户使用手册** 验证整套体系，目前处于第一阶段（建立项目与规范）。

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

## 相关项目

功能核实依据：`etac`、`eta`、`eta-quote`（研发、协议、部署文档）和 `eta-sail-doc`（架构设计）。本项目只引用，不依赖其 Git 子模块。
