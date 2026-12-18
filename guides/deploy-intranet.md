# 在新电脑 + 公司内网 GitLab 部署本手册工程

> 本文给在新电脑上执行部署的 AI Agent（Codex / Claude Code 等）或人阅读。
> 目标：让"Git Markdown → PDF / 飞书"这条链路在内网环境跑通，并完成一次端到端验证。
> 执行过程中遇到本文未覆盖的情况，先停下向负责人确认，不要猜测。

## 0. 部署前需要负责人提供的信息

执行前先向负责人要到以下信息，缺一项都不要开工：

| 项目 | 说明 | 示例 |
| --- | --- | --- |
| GitLab 地址 | 内网 GitLab 的 HTTP(S) 地址 | `https://gitlab.internal.example.com` |
| 仓库地址 | 本工程在 GitLab 上的仓库 | `https://gitlab.internal.example.com/docs/eta-v1-manuals.git` |
| GitLab 账号 | 有仓库写权限的账号；HTTP 方式需要 Access Token | — |
| 飞书应用 | 企业自建应用的 App ID / App Secret（内网飞书或公有云飞书均可） | `cli_xxx` |
| 飞书权限 | 应用的"文档"权限需已开通，见第 4.4 节 | — |
| 飞书登录人 | 用哪个飞书账号登录 lark-cli（建议专人，见 4.2 节说明） | — |
| Pandoc 安装包 | 内网无外网时需要离线安装包 `pandoc-X.Y-windows-x86_64.msi` | — |
| Node.js 安装包 | 内网无外网时需要 `node-vXX-win-x64.msi` | — |
| npm 源 | 内网 npm 镜像地址（若有） | `https://npm.internal.example.com` |
| lark-cli 离线包 | 内网无外网时需要 `@larksuite/cli` 的 tgz 包 | — |

> 如果新电脑可以访问外网，Pandoc / Node / lark-cli 可直接在线安装，跳过对应离线准备。

## 1. 安装基础软件

按顺序安装，每一步装完都要验证。

### 1.1 Git

```
winget install --id Git.Git -e
```

离线环境：运行离线安装包 `Git-2.xx-64-bit.exe`。

验证：`git --version`

### 1.2 Python 3.10+

```
winget install --id Python.Python.3.12 -e
```

离线环境：运行 `python-3.12.x-amd64.exe`，安装时勾选 **Add python.exe to PATH**。

验证：`python --version`（脚本兼容 3.8+，但 3.8 已停止维护，新装建议 3.12）

### 1.3 Pandoc 3.x

```
winget install --id JohnMacFarlane.Pandoc -e
```

离线环境：运行 `pandoc-3.x-windows-x86_64.msi`，默认装到 `%LOCALAPPDATA%\Pandoc\`。
`build.py` 会按以下顺序找 pandoc：PATH → `%LOCALAPPDATA%\Pandoc\pandoc.exe` → `C:\Program Files\Pandoc\` → `C:\soft\pandoc\`。只要装到其中一个位置即可。

验证：`pandoc --version`

### 1.4 Microsoft Edge

Windows 10/11 自带，一般无需安装。`build.py` 用 Edge 的无头打印把 HTML 转成 PDF。

验证：`Test-Path "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"`

### 1.5 Node.js 20+ 与 lark-cli

```
winget install --id OpenJS.NodeJS.LTS -e
npm install -g @larksuite/cli
```

内网有 npm 镜像时：

```
npm config set registry https://npm.internal.example.com
npm install -g @larksuite/cli
```

完全离线时，在有外网的电脑上执行 `npm pack @larksuite/cli`，把得到的 `larksuite-cli-x.y.z.tgz` 拷到新电脑：

```
npm install -g .\larksuite-cli-x.y.z.tgz
```

验证：`lark-cli --version`

### 1.6 Python 依赖

```
python -m pip install pyyaml
```

内网有 PyPI 镜像时：

```
python -m pip install pyyaml -i https://pypi.internal.example.com/simple --trusted-host pypi.internal.example.com
```

验证：`python -c "import yaml; print(yaml.__version__)"`

## 2. 获取仓库并推送到 GitLab

### 2.1 克隆现有仓库到新电脑

**首选：直接从 GitHub 克隆**（新电脑能访问外网时）：

```
git clone https://github.com/wrpys/eta-v1-manuals.git
cd eta-v1-manuals
```

克隆下来的内容与原电脑目录一致（含全部提交历史和 Tag）。原电脑 `build/` 下的生成物不在仓库里，不需要拷贝，装好 Pandoc 后重新执行 `build.py` 即可。

**备选：git bundle 离线搬运**（新电脑不能访问外网时），由负责人在原电脑仓库目录下执行 `git bundle create eta-v1-manuals.bundle --all`，把 `eta-v1-manuals.bundle` 拷到新电脑：

```
git clone eta-v1-manuals.bundle eta-v1-manuals
cd eta-v1-manuals
```

### 2.2 在 GitLab 建仓库并推送

1. 在 GitLab 上新建一个**空仓库**（不要勾选"用 README 初始化"），拿到仓库地址。
2. 把远程地址切到 GitLab：

```
git remote set-url origin https://gitlab.internal.example.com/docs/eta-v1-manuals.git
```

3. HTTP 方式推送时，用户名填 GitLab 账号，密码填 **Access Token**（GitLab → 用户设置 → Access Tokens，勾选 `write_repository`）。不要用登录密码。
4. 推送全部历史和 Tag：

```
git push -u origin main
git push origin --tags
```

验证：

```
git remote -v
git ls-remote --heads origin
```

### 2.3 GitLab 上的后续设置（负责人操作）

- **保护分支**：把 `main` 设为保护分支，禁止直接 push，要求通过 Merge Request 合并。
- **默认分支**：确认是 `main`。
- **Tag 保护**：把 `*/r*` 设为受保护 Tag，只有 Maintainer 能创建，对应"已交付的 Tag 不移动、不删除"的规范。
- **Release**：GitLab 的 Release 功能可挂 PDF 附件。注意 GitLab Release 的附件链接需要登录才能下载，对外交付时建议另存到公司制品库或文件服务器。
- **CI（可选，建议第二阶段做）**：用 `.gitlab-ci.yml` 在 Tag 推送时自动跑 `check.py` 和 `build.py`，产物作为 Job Artifact 保留。Windows 版 Edge 打印在 GitLab Runner 的 Linux 容器里跑不了，CI 里要么用 Windows Runner，要么改用 `weasyprint` 之类的方案——这是后续工作，不在本次部署范围。

## 3. 验证构建链路（不涉及飞书）

在仓库根目录依次执行：

```
python scripts/check.py
python scripts/build.py books/etatrade
python scripts/build.py books/etatrade --edition customers/customer-a
```

期望结果：

- `check.py` 输出 `OK`、`共 0 个问题`
- `build/etatrade/etatrade.pdf` 生成，约 17 页
- `build/etatrade-customer-a/etatrade-customer-a.pdf` 生成，约 9 页

打开 PDF 检查：封面、目录、中文字体正常，截图位置正确。`print.css` 字体栈是 `Microsoft YaHei → PingFang SC → Noto Sans CJK SC → SimSun`，Windows 上正常显示即说明字体命中。

## 4. 配置飞书（重点，和原电脑不能共用配置）

### 4.1 为什么不能直接拷配置

lark-cli 的登录凭证绑定在 **Windows 当前用户的密钥存储**（`dpopKeyProvider: windows-platform-ksp`），不是 `~/.lark-cli/config.json` 里的一串文本。拷贝 `config.json` 到新电脑**无效**，新电脑必须重新走一遍登录。

另外 `publishing/feishu-map.yaml` 里记录的文档 token 是用原账号创建的。换账号登录后，新账号对这些文档可能没有编辑权限，收稿 / 回写会报权限错误。两种处理方式见 4.3。

### 4.2 登录 lark-cli

```
lark-cli auth login --app-id cli_xxx --app-secret xxx
```

登录会打开浏览器完成授权，需要用 **有权限编辑工作稿的飞书账号** 登录。

登录后验证：

```
lark-cli auth status
```

期望看到 `"identity": "user"` 且 `user.status` 为 `ready`。如果显示 `needs_refresh`，任意执行一次 API 调用（如 `lark-cli docs +fetch --doc <token> --doc-format markdown`）会自动刷新。

> 关于登录账号：lark-cli 用的是**个人身份**。谁登录，文档就归谁、权限就按谁算。建议固定一个公共维护账号（如 `docs-bot@公司`）专门用于本工程，避免人员变动后文档失联。如果公司不允许公共账号，至少要把所有飞书工作稿的所有者设为文档组共享文件夹，并把维护人加为可编辑。

### 4.3 重建飞书文档映射

**方式 A：复用原有飞书文档（推荐，保留同事已改内容）**

1. 原账号登录飞书，把 `feishu-map.yaml` 里所有文档的权限改为"组织内获得链接的人可编辑"，或者把新账号加为文档协作者（可编辑）。
2. 新电脑验证能读到：

```
python scripts/sync-feishu.py --check
```

   输出每章的修订号、不报权限错误即说明成功。之后流程与原来一致。

**方式 B：新建一套飞书文档**

1. 把 `publishing/feishu-map.yaml` 改成：

```yaml
documents: []
```

2. 逐章推送（以登录章节为例）：

```
python scripts/feishu-push.py books/etatrade/chapters/login.md
```

   脚本会在飞书新建文档，并把 token 写回 `feishu-map.yaml`。
3. 把生成的文档链接发给需要编辑的同事。

> 方式 B 会丢掉原飞书文档里**尚未收稿**的修改，执行前先在原电脑上跑一次 `sync-feishu.py` 把改动收干净。

### 4.4 飞书应用权限检查

如果登录成功但 `docs +fetch` / `+update` 报权限不足，到飞书开放平台 → 应用 → 权限管理，确认至少开通：

- `docx:document`（读写文档）
- `drive:drive`（上传图片等素材）
- `docs:document.media:upload`（图片上传）

开通后需要**重新发布应用版本**，并让登录人重新授权一次。

## 5. 端到端验证

按下面顺序跑一遍完整链路，全部通过才算部署完成：

| 步骤 | 操作 | 期望 |
| --- | --- | --- |
| 1 | 在飞书打开"登录"章节工作稿，在"功能说明"末尾随便加几个字并保存 | — |
| 2 | `python scripts/sync-feishu.py` | 显示 `[PULL] .../login.md 已收稿` |
| 3 | `git --no-pager diff` | 只看到刚加的几个字，图片和步骤编号没变 |
| 4 | `git add -A && git commit -m "test: 飞书收稿验证" && git push` | 推送到 GitLab 成功 |
| 5 | `python scripts/sync-feishu.py --writeback books/etatrade/chapters/login.md` | 显示 `[PUSH] ...` |
| 6 | `python scripts/sync-feishu.py --check` | 两章都 `[SAME]` |
| 7 | `python scripts/build.py books/etatrade` | PDF 生成，打开确认刚加的字在 PDF 里 |
| 8 | 在 GitLab 上对当前提交打 Tag `etatrade/general/r-test`，验证后删除 | Tag 出现在 GitLab 的 Tags 页 |

验证通过后，把第 1 步加的字删掉，再走一遍 2–5 收稿推送，或者直接 `git revert` 那个测试提交并回写飞书。

## 6. 定时检查飞书更新（可选）

如果希望自动检查飞书有没有同事的修改，可以设置一个工作日定时任务，内容是"在仓库里运行 `python scripts/sync-feishu.py --check`，有更新则收稿并汇报"。本工程在原电脑上用的是 Codex 的定时自动化；在内网电脑上也可以用 Windows 任务计划程序执行：

```
schtasks /create /tn "EtaFeishuCheck" /tr "cmd /c cd /d D:\path\to\eta-v1-manuals && set PYTHONIOENCODING=utf-8 && python scripts\sync-feishu.py --check > feishu-check.log 2>&1" /sc weekly /d MON,TUE,WED,THU,FRI /st 10:00
```

注意这只做检查，收稿、审查 diff、提交仍需人工或 Agent 完成。

## 7. 已知坑点（原电脑踩过的）

1. **飞书导出会打乱"有序列表 + 内嵌图片"**：步骤 1 后面插的截图会被挤到列表外，步骤编号也会丢。写章节时截图不要插在步骤中间；收稿后一定要看 diff，格式乱了的章节 `git checkout -- <文件>` 回退并把 `feishu-map.yaml` 的 `revision` 改回原值。
2. **飞书图片必须走 XML**：Markdown 的 `![](...)` 直接发到飞书会失败，`feishu-push.py` 已经转成 `<img path="..."/>`，不要绕过脚本手工拼。
3. **`feishu-push.py --update` 是全文覆盖**：会丢掉飞书侧未收稿的修改，执行前必须先 `sync-feishu.py`。
4. **GitHub Release / GitLab Release 的中文附件名会被改掉**：`build.py` 生成的 PDF 文件名含中文，上传后可能变成乱码。交付时要么重命名为英文，要么放到公司制品库 / 文件服务器。
5. **Git 推送网络不稳**：内网一般没有这个问题；外网 GitHub 曾出现 `Connection was reset`，重试即可。
6. **CRLF 警告**：仓库 `.gitattributes` 要求 LF，脚本写出的文件统一用 LF。手动编辑时注意编辑器不要自动转 CRLF。

## 8. 部署完成后的交付物清单

- [ ] 新电脑上 `check.py` / `build.py` 通过，PDF 可正常打开
- [ ] GitLab 仓库已推送，`main` 和所有 Tag 都在
- [ ] `main` 已设为保护分支，Tag 规则已配置
- [ ] lark-cli 已用维护账号登录，`auth status` 为 ready
- [ ] `sync-feishu.py --check` 能读到所有章节，无权限错误
- [ ] 第 5 节端到端验证 8 步全部通过
- [ ] `publishing/feishu-map.yaml` 已按方式 A 或 B 更新并提交
- [ ] 负责人已确认飞书工作稿的权限设置（谁能编辑、谁是所有者）

