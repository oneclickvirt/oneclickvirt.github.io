---
outline: deep
---

# ECS

[![Build and Release](https://github.com/oneclickvirt/ecs/actions/workflows/build_binary.yaml/badge.svg)](https://github.com/oneclickvirt/ecs/actions/workflows/build_binary.yaml)

[![FOSSA Status](https://app.fossa.com/api/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs.svg?type=shield)](https://app.fossa.com/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs?ref=badge_shield)

[![Hits](https://hits.spiritlhl.net/goecs.svg?action=hit&title=Hits&title_bg=%23555555&count_bg=%230eecf8&edge_flat=false)](https://hits.spiritlhl.net) [![Downloads](https://ghdownload.spiritlhl.net/oneclickvirt/ecs?color=36c600)](https://github.com/oneclickvirt/ecs/releases)

融合怪测评项目 - Go 版本

除可选的环境安装步骤仍会调用 shell 外，项目本体不依赖额外 shell 文件。环境安装只是为了提升测试准确度，极端情况下即使不安装这些依赖，也依然可以完成大部分测试。

如有问题请 [issues](https://github.com/oneclickvirt/ecs/issues) 反馈。

Go 版本：[https://github.com/oneclickvirt/ecs](https://github.com/oneclickvirt/ecs)

Shell 版本：[https://github.com/spiritLHLS/ecs](https://github.com/spiritLHLS/ecs)

---

## **适配系统和架构**

### **编译与测试支持情况**
| 编译支持的架构             | 测试支持的架构 | 编译支持的系统             | 测试支持的系统 |
|---------------------------|--------------|---------------------------|---------------|
| amd64                     | amd64        | Linux                     | Linux         |
| arm64                     | arm64        | Windows                   | Windows       |
| arm                       |              | macOS(Darwin)             | macOS         |
| 386                       |              | FreeBSD                   |               |
| mips,mipsle               |              | Android                   |               |
| mips64,mips64le           |              |                           |               | 
| ppc64,ppc64le             |              |                           |               |
| s390x                     | s390x        |                           |               |
| riscv64                   |              |                           |               |

> 更多架构与系统请自行测试或编译，如有问题请开 issues。

### **待支持的系统**

| 系统           | 说明                       |
|----------------|---------------------------|
| OpenBSD/NetBSD | 部分Golang的官方库暂未支持本系统(尤其是 net 相关项目) |

---

## **功能**

- 系统基础信息查询，IP基础信息并发查询：[basics](https://github.com/oneclickvirt/basics)、[gostun](https://github.com/oneclickvirt/gostun)
- CPU 测试：[cputest](https://github.com/oneclickvirt/cputest)，支持 sysbench(lua/golang版本)、geekbench、winsat
- 内存测试：[memorytest](https://github.com/oneclickvirt/memorytest)，支持 sysbench、dd、winsat、mbw、stream
- 硬盘测试：[disktest](https://github.com/oneclickvirt/disktest)，支持 dd、fio、winsat
- 流媒体平台解锁测试并发查询：[UnlockTests](https://github.com/oneclickvirt/UnlockTests)，逻辑借鉴 [RegionRestrictionCheck](https://github.com/lmc999/RegionRestrictionCheck) 等
- IP 质量/安全信息并发查询：二进制文件编译至 [securityCheck](https://github.com/oneclickvirt/securityCheck)
- 邮件端口测试：[portchecker](https://github.com/oneclickvirt/portchecker)
- 上游及回程路由线路检测：借鉴 [zhanghanyun/backtrace](https://github.com/zhanghanyun/backtrace)，二次开发至 [oneclickvirt/backtrace](https://github.com/oneclickvirt/backtrace)
- 三网路由测试：基于 [NTrace-core](https://github.com/nxtrace/NTrace-core)，二次开发至 [nt3](https://github.com/oneclickvirt/nt3)
- 网速测试：基于公开的 [speedtest.net](https://github.com/spiritLHLS/speedtest.net-CN-ID) 和 [speedtest.cn](https://github.com/spiritLHLS/speedtest.cn-CN-ID) 数据，开发至 [oneclickvirt/speedtest](https://github.com/oneclickvirt/speedtest)；`speedtest v0.0.25` 锁定 `showwin/speedtest-go v1.8.2`，其用户配置请求会使用每次不同的缓存旁路参数，避免共享 CDN 返回其他客户端的配置
- 三网 Ping 值测试：借鉴 [ecsspeed](https://github.com/spiritLHLS/ecsspeed)，二次开发至 [pingtest](https://github.com/oneclickvirt/pingtest)
- 支持root或admin环境下测试，支持非root或非admin环境下测试，支持离线环境下进行测试；在线且本地 DNS 确认不可用时可使用进程内 DoH/DoT 继续测试，不改写系统 DNS 文件，短暂网络波动会保留系统解析
**本项目初次使用建议查看说明：[跳转](https://github.com/oneclickvirt/ecs/blob/master/README_NEW_USER.md)**

---

## **无本地 DNS 的在线环境**

默认 `-dns-mode=auto` 保留系统 DNS，只有多个独立探测均确认本地解析器不可用时才回退。成功响应或 NXDOMAIN 都视为系统解析可用；超时、SERVFAIL、丢包和短暂网络错误均为不确定结果，不会直接切换到公共 DNS。

确认本地 DNS 失效后，程序会通过内置的固定地址对公共上游执行真实 TLS DNS 查询，按实际查询延迟选择可用的非过滤 DoH 或 DoT 服务。固定地址只用于引导这些上游，普通测试域名仍使用所选上游的实时 DNS 回应。

- `-dns-mode=auto`：默认模式，仅在确认本地 DNS 失效后自动选择最快的已校验 DoH 或 DoT。
- `-dns-mode=system`：只使用系统 DNS；Android/Termux 的原有 resolver 文件修复逻辑仅在此模式使用。
- `-dns-mode=doh`：强制使用内置 DoH。
- `-dns-mode=dot`：强制使用内置 DoT。

回退仅作用于当前进程，不会改写 `/etc/resolv.conf` 或 `/etc/hosts`。`-ut-dns` 是流媒体解锁模块的独立显式 DNS 覆盖，不会被此机制替换；留空时才会继承当前进程解析器。上游地址清单由 `basics v0.0.34` 嵌入；候选地址必须通过固定地址 TLS 和真实 DNS 报文校验后才会进入清单，不会因为网上出现过就直接使用。发布 tag 前和定时 CI 都会刷新、验证并同步该清单。

安装脚本尚未下载到本机前，系统无法使用程序内回退。若主机在线但本地 DNS 不可用，需要支持 DoH 的 curl（例如 curl 7.62+）先引导下载：

```bash
export noninteractive=true && curl --doh-url https://cloudflare-dns.com/dns-query --resolve cloudflare-dns.com:443:1.1.1.1,1.0.0.1 -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
```

脚本下载完成后，`goecs.sh` 和独立 `ipcheck.sh` 仍会先按原方式执行网络请求；只有 curl 明确报出 `Could not resolve host` 时才会以嵌入清单发起固定地址 DoH 引导、实测并缓存本次运行中最低延迟的可用上游。超时、TLS/HTTP/CDN/代理错误、丢包等均不视为 DNS 缺失，保持原始失败结果，不会擅自切换解析器。

---

## **使用说明**

### **Linux/FreeBSD/macOS**

#### **Homebrew**

适用于 macOS 和 Linux（ARM64 或 x86-64）。

```bash
brew tap oneclickvirt/tap
brew trust --formula oneclickvirt/tap/goecs
brew install oneclickvirt/tap/goecs
goecs
```

旧版 Homebrew 若没有 `brew trust` 命令，可直接执行 `brew install oneclickvirt/tap/goecs`。
升级时执行 `brew update && brew upgrade oneclickvirt/tap/goecs`。

#### **一键命令**

**一键命令**将默认**不安装依赖**，默认**不更新包管理器**，默认**无交互模式**

- **国际用户无加速：**

  ```bash
  export noninteractive=true && curl -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
  ```

- **国际/国内使用 CDN 加速：**

  ```bash
  export noninteractive=true && curl -L https://cdn.spiritlhl.net/https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
  ```

- **国内用户使用 CNB 加速：**

  ```bash
      export noninteractive=true && export CN=true && curl -L https://cnb.cool/oneclickvirt/ecs/-/git/raw/main/goecs.sh -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
  ```

- **短链接：**

  ```bash
  export noninteractive=true && curl -L https://bash.spiritlhl.net/goecs -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
  ```

  或

  ```bash
  export noninteractive=true && curl -L https://ba.sh/JrVa -o goecs.sh && chmod +x goecs.sh && ./goecs.sh install && goecs
  ```

**如果需要测试更准确，请按照下面的详细说明进行安装，添加非必需的依赖**

#### **详细说明**

以下命令可控制**是否安装依赖**，**是否更新包管理器**，**交互模式和无交互模式**

<details>
<summary>展开查看详细说明</summary>

1. **下载脚本**

   **国际用户无加速：**

   ```bash
   curl -L https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh
   ```

   **国际/国内使用 CDN 加速：**

   ```bash
   curl -L https://cdn.spiritlhl.net/https://raw.githubusercontent.com/oneclickvirt/ecs/master/goecs.sh -o goecs.sh && chmod +x goecs.sh
   ```

   **国内用户使用 CNB 加速：**

   ```bash
      export CN=true && curl -L https://cnb.cool/oneclickvirt/ecs/-/git/raw/main/goecs.sh -o goecs.sh && chmod +x goecs.sh
   ```

2. **更新包管理器（可选择）并安装环境**

   ```bash
   ./goecs.sh env
   ```

   **无交互模式：**

   ```bash
   export noninteractive=true && ./goecs.sh env
   ```

3. **安装 `goecs` 本体(仅下载二进制文件无依赖安装)**

   ```bash
   ./goecs.sh install
   ```

4. **升级 `goecs` 本体**

   ```bash
   ./goecs.sh upgrade
   ```

5. **卸载 `goecs` 本体**

   ```bash
   ./goecs.sh uninstall
   ```

6. **帮助命令**

   ```bash
   ./goecs.sh -h
   ```

7. **唤起菜单**

   ```bash
   goecs
   ```

</details>

---

#### **命令参数化**

<details>
<summary>展开查看各参数说明</summary>

```bash
Usage: goecs [options]
  -backtrace
        Enable/Disable backtrace test (in 'en' language or on windows it always false) (default true)
  -basic
        Enable/Disable basic test (default true)
  -ut
        Enable/Disable unlock media test (default true)
  -cpu
        Enable/Disable CPU test (default true)
  -cpum string
        Set CPU test method (supported: sysbench, geekbench, winsat) (default "sysbench")
  -cpu-method string
        Set CPU test method (supported: sysbench, geekbench, winsat) (default "sysbench")
  -cput string
        Set CPU test thread mode (supported: single, multi) (default "multi")
  -cpu-thread string
        Set CPU test thread mode (supported: single, multi) (default "multi")
  -disk
        Enable/Disable disk test (default true)
  -diskm string
        Set disk test method (supported: fio, dd, winsat) (default "fio")
  -disk-method string
        Set disk test method (supported: fio, dd, winsat) (default "fio")
  -diskmc
        Enable/Disable multiple disk checks, e.g., -diskmc=false
  -diskp string
        Set disk test path, e.g., -diskp /root
  -dns-mode string
        DNS mode (auto=preserve system then encrypted fallback, system=system DNS only, doh=force DoH, dot=force DoT) (default "auto")
  -email
        Enable/Disable email port test (default true)
  -h    Show help information
  -help
        Show help information
  -l string
        Set language (supported: en, zh) (default "zh")
  -lang string
        Set language (supported: en, zh) (default "zh")
  -log
        Enable/Disable logging in the current path
  -memory
        Enable/Disable memory test (default true)
  -memorym string
        Set memory test method (supported: stream, sysbench, dd, winsat, auto) (default "stream")
  -memory-method string
        Set memory test method (supported: stream, sysbench, dd, winsat, auto) (default "stream")
  -menu
        Enable/Disable menu mode, disable example: -menu=false (default true)
  -nt3
        Enable/Disable NT3 test (in 'en' language or on windows it always false) (default true)
  -nt3loc string
        Specify NT3 test location (supported: GZ, SH, BJ, CD, ALL for Guangzhou, Shanghai, Beijing, Chengdu and all) (default "GZ")
  -nt3-location string
        Specify NT3 test location (supported: GZ, SH, BJ, CD, ALL for Guangzhou, Shanghai, Beijing, Chengdu and all) (default "GZ")
  -nt3t string
        Set NT3 test type (supported: both, ipv4, ipv6) (default "ipv4")
  -nt3-type string
        Set NT3 test type (supported: both, ipv4, ipv6) (default "ipv4")
  -ping
        Enable/Disable ping test
  -security
        Enable/Disable security test (default true)
  -speed
        Enable/Disable speed test (default true)
  -spnum int
        Set the number of servers per operator for speed test (default 2)
  -tgdc
        Enable/Disable Telegram DC test
  -upload
        Enable/Disable upload the result (default true)
  -v    Display version information
  -version
        Display version information
  -web
        Enable/Disable popular websites test
```
</details>

---

### **Windows**

1. 下载带 exe 文件的压缩包：[Releases](https://github.com/oneclickvirt/ecs/releases)
2. 解压后，右键以管理员模式运行。

PS：如果是在虚拟机环境中运行，不以管理员模式启动通常也可以，因为虚拟机缺少部分原生测试工具时会自动启用替代方案。
PPS：暂时不要下载带 GUI 标签的 exe 文件，相关适配还不完整，优先使用常规 CI 产物压缩包。

---

### **Docker**

<details>
<summary>展开查看使用说明</summary>

国际镜像地址：https://hub.docker.com/r/spiritlhl/goecs

请确保执行下述命令前本机已安装Docker

特权模式+host网络

```shell
docker run --rm --privileged --network host spiritlhl/goecs:latest -menu=false
```

非特权模式+非host网络

```shell
docker run --rm spiritlhl/goecs:latest -menu=false
```

使用Docker执行测试，硬件测试会有一些偏差和虚拟化架构判断失效，还是推荐直接测试而不使用Docker测试。

国内阿里云镜像加速

请确保执行下述命令前本机已安装Docker

特权模式+host网络

```shell
docker run --rm --privileged --network host crpi-8tmognxgyb86bm61.cn-guangzhou.personal.cr.aliyuncs.com/oneclickvirt/ecs:latest -menu=false
```

非特权模式+非host网络

```shell
docker run --rm crpi-8tmognxgyb86bm61.cn-guangzhou.personal.cr.aliyuncs.com/oneclickvirt/ecs:latest -menu=false
```

国内 CNB 镜像加速：https://cnb.cool/oneclickvirt/ecs/-/packages/docker/ecs

请确保执行下述命令前本机已安装Docker

特权模式+host网络

```shell
docker run --rm --privileged --network host docker.cnb.cool/oneclickvirt/ecs:latest -menu=false
```

非特权模式+非host网络

```shell
docker run --rm docker.cnb.cool/oneclickvirt/ecs:latest -menu=false
```

</details>

---

### **DeepSeek Harness 插件**

```bash
dsh plugin --profile web add dsh-plugin-goecs
```

<details>
<summary>展开查看插件安装和使用说明</summary>

支持 Linux、macOS 和 Windows 的 DSH 宿主，插件要求 DSH `>=0.2.2-rc.1 <0.3.0-0` 和 Node.js 22.6 以上版本。npm 版 DSH CLI 另有宿主要求，例如 `0.2.2-rc.5` 需 Node.js 24.9 以上版本。

- **Web**：安装后用 `dsh --profile web` 启动，已运行时重启该配置。更新命令为 `dsh plugin --profile web add dsh-plugin-goecs@latest`。用 `dsh plugin --profile web list dsh-plugin-goecs --depth 0` 核对安装版本。安装源暂时返回旧版时，可把 `@latest` 换成 npm 页面上的具体版本号。
- **Desktop**：打开 **插件 → 添加插件 → 安装第三方插件**，输入 `dsh-plugin-goecs`，安装并启用。本地安装可先执行 `npm pack dsh-plugin-goecs --ignore-scripts`，再选择生成的 `.tgz`。Web 也支持在 `dsh plugin --profile web add` 后填写该本地文件的路径。更新使用 Desktop 插件列表，并按提示重启。
- **CLI／CI**：在实际使用的 DSH 配置中安装，例如 `dsh plugin --profile headless add dsh-plugin-goecs`。宿主提供 `tools` 服务时可用 `goecs_info`、`goecs_run` 和 `goecs_task`。检测到代理时，在无界面任务中显式选择代理或直连。

从侧栏打开 **Go 融合怪**，先选择本机或 SSH 主机，再选择测试选项。插件会查找已有的 GoECS 程序或已校验缓存，需要时下载对应架构版本。首次连接 SSH 时核对主机指纹，远端找不到可用程序时可通过 SSH 上传已校验的本体。高级参数默认折叠，选项 2 使用并发测试。

本机测试默认先请求管理员权限，可在插件设置中关闭，也可在提示中选择以当前账号运行。检测到代理时按提示选择代理或直连，原生 TCP、ICMP 和路由测试仍按系统路由运行。

测试期间实时显示进度，测试完成或停止后再显示报告。默认公开上传并生成分享链接，可在测试选项中关闭。取得链接时默认使用 Pastebin 模式二，复制时带上解读、比较和排名。未取得链接时默认使用模式一（TXT），Markdown 和 JSON 可通过阅读模式切换。切换 DSH 页面会保留当前任务和已显示的结果。历史记录保存在插件数据目录，可添加备注、查看分享链接、单条或批量删除。

[插件发布包](https://www.npmjs.com/package/dsh-plugin-goecs)

</details>

---

### 从源码进行编译

<details>
<summary>展开查看编译说明</summary>

1. 克隆仓库的 public 分支
```bash
git clone -b public https://github.com/oneclickvirt/ecs.git
cd ecs
```

2. 安装 Go 环境（如已安装可跳过）

选择 Go 1.25.4 版本进行安装

```bash
curl -L https://cdn.spiritlhl.net/https://raw.githubusercontent.com/spiritLHLS/one-click-installation-script/main/install_scripts/go.sh -o go.sh && chmod +x go.sh && bash go.sh 
```

3. 编译
```bash
go build -o goecs
```

4. 运行测试
```bash
./goecs -menu=false
```

支持的编译参数：
- GOOS：支持 linux、windows、darwin、freebsd、openbsd
- GOARCH：支持 amd64、arm、arm64、386、mips、mipsle、s390x、riscv64

跨平台编译示例：
```bash
# 编译 Windows 版本
GOOS=windows GOARCH=amd64 go build -o goecs.exe
# 编译 macOS 版本
GOOS=darwin GOARCH=amd64 go build -o goecs_darwin
```
</details>

---

## QA

#### Q: 为什么默认使用sysbench而不是geekbench

#### A: 比较二者特点

| 比较项             | sysbench | geekbench |
|------------------|----------|-----------|
| 适用范围         | 轻量级，几乎可在任何服务器上运行 | 重量级，小型机器无法运行 |
| 测试要求         | 无需网络，无特殊硬件需求 | 需联网，IPV4环境，至少1G内存 |
| 开源情况         | 基于LUA，开源，可自行编译各架构版本 | 官方二进制闭源代码，不支持自行编译 |
| 测试稳定性       | 核心测试组件10年以上未变 | 每个大版本更新测试项，分数不同版本间难以对比(每个版本对标当前最好的CPU) |
| 测试内容         | 仅测试计算性能 | 覆盖多种性能测试，分数加权计算，但部分测试实际不常用 |
| 适用场景         | 适合快速测试，仅测试计算性能 | 适合综合全面的测试 |
| 排行榜         | [sysbench.spiritlhl.net](https://sysbench.spiritlhl.net/) | [browser.geekbench.com](https://browser.geekbench.com/) |

且```goecs```测试使用何种CPU测试方式可使用参数指定，默认只是为了更多用户快速测试的需求

#### Q: 为什么使用Golang而不是Rust重构

#### A: 因为网络相关的项目目前以Golang语言为趋势，大多组件有开源生态维护，Rust很多得自己手搓，~~我懒得搞~~我没那个技术力

#### Q: 为什么不继续开发Shell版本而是选择重构

#### A: 因为太多千奇百怪的环境问题了，还是提前编译好测试的二进制文件比较容易解决环境问题(泛化性更好)

#### Q: 每个测试项目的说明有吗？

#### A: 每个测试项目有对应的维护仓库，自行点击查看仓库说明

#### Q: 测试进行到一半如何手动终止？

#### A: 按 `Ctrl+C` 终止程序。终止后依然会在当前目录下生成 `goecs.txt` 文件和分享链接，里面会保留已经完成的测试结果。

#### Q: 非Root环境如何进行测试？

#### A: 可以先尝试手动执行安装命令。若确实无法安装依赖，也没关系，直接去 release 页面下载对应架构的压缩包，解压后执行即可，只要当前环境允许运行该文件。若可用 Docker，也可以直接通过 Docker 运行。

## 致谢

感谢
[DKLYDataHub - IP Geolocation Data](https://data.dkly.net) 
[he.net](https://he.net) [bgp.tools](https://bgp.tools) [ipinfo.io](https://ipinfo.io) [maxmind.com](https://www.maxmind.com/en/home) [cloudflare.com](https://www.cloudflare.com/) [ip.sb](https://ip.sb) [scamalytics.com](https://scamalytics.com) [abuseipdb.com](https://www.abuseipdb.com/) [ip2location.com](https://ip2location.com/) [ip-api.com](https://ip-api.com) [ipregistry.co](https://ipregistry.co/) [ipdata.co](https://ipdata.co/) [ipgeolocation.io](https://ipgeolocation.io) [ipwhois.io](https://ipwhois.io) [ipapi.com](https://ipapi.com/) [ipapi.is](https://ipapi.is/) [ipqualityscore.com](https://www.ipqualityscore.com/) [bigdatacloud.com](https://www.bigdatacloud.com/) [virustotal.com](https://www.virustotal.com/) [ipfighter.com](https://ipfighter.com/) [getipintel.net](http://check.getipintel.net/) [fraudlogix.com](https://fraudlogix.com) 等网站提供的API进行检测，感谢互联网各网站提供的查询资源

感谢

<a href="https://h501.io/?from=69" target="_blank">
  <img src="https://github.com/spiritLHLS/ecs/assets/103393591/dfd47230-2747-4112-be69-b5636b34f07f" alt="h501" style="height: 50px;">
</a>

提供的免费托管支持本开源项目的共享测试结果存储

同时感谢以下平台提供编辑和测试支持

<a href="https://www.jetbrains.com/go/" target="_blank">
  <img src="https://resources.jetbrains.com/storage/products/company/brand/logos/GoLand.png" alt="goland" style="height: 50px;">
</a>

<a href="https://community.ibm.com/zsystems/form/l1cc-oss-vm-request/" target="_blank">
  <img src="https://linuxone.cloud.marist.edu/oss/resources/images/linuxonelogo03.png" alt="ibm" style="height: 50px;">
</a>

<a href="https://console.zmto.com/?affid=1524" target="_blank">
  <img src="https://console.zmto.com/templates/2019/dist/images/logo_dark.svg" alt="zmto" style="height: 50px;">
</a>

## History Usage

![goecs](https://hits.spiritlhl.net/chart/goecs.svg)

## Stargazers over time

[![Stargazers over time](https://api.star-history.com/chart?repos=oneclickvirt/ecs&type=date)](https://www.spiritlhl.net)

## License
[![FOSSA Status](https://app.fossa.com/api/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs.svg?type=large)](https://app.fossa.com/projects/git%2Bgithub.com%2Foneclickvirt%2Fecs?ref=badge_large)
