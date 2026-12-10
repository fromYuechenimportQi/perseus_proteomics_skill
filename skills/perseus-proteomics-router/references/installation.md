# 安装 Perseus 3.0.1 与设置共享路径

## 给用户的安装步骤

1. 从官方页面下载 Perseus `v3.0.1.0`。下载入口指向最新版本，下载前核对页面显示的版本，并按页面要求填写信息及确认许可。[Perseus 官方下载](https://maxquant.org/download_asset/perseus/latest)
2. 将压缩包完整解压到本地，找到包含 `StartPerseus.bat` 和 `bin/PerseusCmd.dll` 的安装目录。
3. 在 Windows 安装 **.NET 8 Desktop Runtime**。Windows x64 选择 x64 安装包。Desktop Runtime 包含命令行所需的 .NET Runtime，安装后可用 `StartPerseus.bat` 启动图形界面。[Microsoft .NET 8 下载](https://dotnet.microsoft.com/zh-cn/download/dotnet/8.0)
4. 把该安装目录发给 Agent，例如「我的 Perseus 目录是 `C:\Tools\Perseus`」。已经安装时，直接提供目录即可。

## 给 Agent 的路径用法

处理 Perseus 请求时，先从当前加载的 `SKILL.md` 定位整套技能所在的同级目录，把它的绝对路径设为 `$skillsDir`。直接使用仓库时，可在仓库根目录用下面的第一行找到 `skills/`。使用已安装的副本时，换成该副本所在的技能目录，例如 `.agents/skills` 或 `.claude/skills`。`get` 会核对路径和版本，再返回 `PerseusCmd.dll` 的绝对路径。

```powershell
$skillsDir = (Resolve-Path 'skills').Path
$setup = Join-Path $skillsDir 'perseus-proteomics-router/scripts/perseus_installation.py'
$cli = python -B $setup get
if ($LASTEXITCODE -ne 0) { throw 'Perseus 3.0.1 is not configured or is unavailable' }
$perseusBin = Split-Path -Parent $cli
$perseusDir = Split-Path -Parent $perseusBin
```

还没有保存路径时，向用户提供上面的安装步骤和链接，并请对方提供解压目录。已保存的路径失效时，按命令反馈请用户提供正确目录或补齐对应的运行时。查询能力、读取说明或收录 XML 等静态操作可以先完成，同时附上安装指引。需要运行 Perseus 时，先取得可用路径。

收到用户提供的目录后，直接运行 `set`。将示例路径替换成用户实际给出的目录。仓库内的技能将配置保存到仓库根目录的 `.perseus/installation.json`，安装副本将配置保存在 Router 技能目录的 `.perseus/installation.json`。两个位置均由 Git 忽略，同一套技能共用一份配置。

```powershell
python -B $setup set 'C:\Tools\Perseus'
```

运行会话时用 `$cli`，准备注释文件时从 `$perseusBin` 定位 `conf/annotations`。会话若保存了其他安装环境的注释来源，按当前安装环境的选项重新绑定 `Source`。[Perseus 注释技能](../../perseus-uniprot-annotation/SKILL.md)
