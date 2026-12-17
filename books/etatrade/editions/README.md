# 特定版本

本目录维护软件版本差异和客户专属差异，**只写差异内容，不复制整套手册**。

```text
editions/
├── software/            # 指定软件版本
│   └── v1.9/
│       ├── edition.yaml # 版本定义：标题、软件版本、章节清单
│       └── chapters/    # 与通用版有差异的章节（路径与通用版一致，存在即覆盖）
└── customers/           # 指定客户版本
    └── customer-a/
        ├── edition.yaml
        └── chapters/
```

## 规则

- `edition.yaml` 的 `chapters` 是**授权章节清单**，只有列出的章节会被发布。
- `chapters/` 下与通用版同路径的文件会覆盖通用版；没有的沿用通用版。
- 客户代号使用 `customer-a` 这类代号，不要写客户真实名称。
- 构建：`python scripts/build.py books/etatrade --edition customers/customer-a`
