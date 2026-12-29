---
outline: deep
---

# Usage Guide

This document provides detailed instructions on how to use this panel. If you have any questions, please join the group for assistance from administrators: https://t.me/oneclickvirt

## Switch to English

If the panel opens in Chinese, click **English** in the top-right corner of the setup, sign-in, or panel page. This changes the language in your current browser.

![OneClickVirt sign-in page after switching to English](./images/language-switch.jpg)

To make English the default, sign in as an administrator. Go to **System Configuration → Other Configuration**, choose **English** under **Default System Language**, and click **Save Current Configuration**.

![English selected as the default system language](./images/default-language.jpg)

Once you change the default, browsers that have already visited the panel also switch on their next visit or refresh. Users can then choose their own language from the top-right corner again.

## User Management

After signing in as an administrator, open **User Management**. If you set a strong password during initialization, you can skip the reset. To change a password, find the account, click **Reset Password**, and confirm.

![Reset Password dialog](./images/resetuserpassword.jpg)

Resetting the password will automatically generate a strong password, which is displayed only once. Be sure to copy and save it to avoid forgetting it.

To change the account type, click **Edit** for the account, change **User Type**, and save.

![Edit User form](./images/edituser.jpg)

Administrators can click on the avatar in the upper right corner, where the dropdown menu has a button to switch between administrator and regular user views. If you need to test any features, you can directly use the administrator user for testing. (Regular users do not have this view switching button)

![Switch views from the administrator menu](./images/switch.jpg)

## Managing Nodes

Before adding a node, make sure at least one supported virtualization stack is already installed on that node.

From the panel host, test connectivity to the node IP first. A latency below 300 ms with low packet loss is recommended. Otherwise, SSH/API operations may fail intermittently.

Go to **Provider Management**, click **Add Server**, choose **SSH Direct Entry**, and click **Next**. Complete the required settings below first. For a node that uses the Agent, see [Manage a node with Agent mode](./oneclickvirt_custom.md#manage-a-node-with-agent-mode).

### Basic Information (Required)

![Basic node information](./images/base1.jpg)

Use only letters and numbers for the server name, avoid special characters, and keep it short (recommended within 6 characters). This name is used as the default prefix when new instances are created.

For server type, select the virtualization technology that is actually installed on the node. Docker nodes create containers only by default; other types can create virtual machines.

For SSH address, enter the node's public IPv4 address or reachable private SSH address. This value is used for both SSH and API access.

For NAT port mapping, port IP has higher priority. If port IP is empty, the SSH address IP is used. Neither field must be a public IPv4 address.

Choose **Clean Node** for an empty node. If it already has instances, choose **Node with Instances** and enable **Auto Import Instances** to bring them under management. You can choose an owner for the imported instances. Leave it blank to use the current administrator. Check the task list after saving. Agent nodes start discovery when the Agent comes online.

![Node with Instances and import settings](./images/base2.jpg)

In the port field, fill in the port for SSH connection to the node.

Description is optional metadata for admins only.

Status is enabled by default. After health check passes, regular users can apply for and claim instances.

Architecture must match the node architecture. Currently supported: amd64 and arm64.

### Connection Configuration (Required)

![SSH connection settings](./images/connect.jpg)

Using the root account is recommended because automatic API setup installs required dependencies. Non-root accounts may hit permission issues.

Password is the SSH login password. Key-based login is also supported.

SSH timeout values are used for connectivity probing and fault tolerance tuning.

After filling in the SSH details, click **Test SSH Connection**. A successful test shows a recommended timeout. Click **Apply Recommended** to use it.

![Successful SSH test with recommended timeout](./images/sshtest.jpg)

The latency displayed here reflects command execution round-trip time, not just ICMP ping, so values around 2 seconds can still be normal.

These settings are designed to support nodes with unstable links to the panel host. Higher values mean higher fault tolerance.

Execution timeout generally doesn't need modification unless your node's performance is particularly weak and command execution takes a long time.

### Location Information (Optional)

![Node location settings](./images/location.jpg)

Directly enter a specific country and click to select. Most countries already have presets with corresponding flag icons.

After setting the location, regular users will be able to see the corresponding flag and region in the application interface, along with the automatically matched continent.

You can optionally fill in the corresponding city. Not filling it in is fine and doesn't affect usage.

### Instance Type and Quantity Limits (Required)

![Container and VM support and instance counts](./images/setvirt.jpg)

For docker type nodes, only containers can be created. Other virtualization types support creating both containers and virtual machines (provided the node itself supports it; forced creation on unsupported nodes will automatically fail).

If you don't need to create virtual machines, be sure to uncheck the virtual machine option.

If the quantity limit maintains the default parameter of 0, it means no node-level quantity limit for this type of instance.

For container type, it's recommended to set the quantity according to the following formula:

Node free storage disk size / Minimum disk size of instances to be distributed = Maximum number of instances

For virtual machine type:

Node free memory size (including virtual memory) / Minimum memory size of instances to be distributed = Number of instances

The reason for this calculation is that containers generally don't limit total CPU quantity and memory size, but limit disk size, while memory is usually the bottleneck for the number of virtual machines that can be created.

If you need to overcommit, the values obtained from the above calculation rules can be appropriately increased, and the following configuration should be set up.

### Resource Overcommitment Configuration (Optional)

Overcommitment resource configuration means whether to strictly limit corresponding resources. Removing limits means no checks will be performed and forced creation may occur, which may lead to creation task failures.

![Container resource limits](./images/setct.jpg)

By default, container type doesn't limit total CPU and memory pre-allocation, but limits total pre-allocated disk capacity to achieve optimal resource sharing and maximum number of instances. Generally doesn't need modification.

![Virtual machine resource limits](./images/setvm.jpg)

By default, virtual machine type limits all resources, with the maximum total pre-allocated resources not exceeding actual resource size.

For ProxmoxVE, there's also a storage pool name setting for the disk to be created. If it's a multi-disk PVE, you need to set which storage pool to create on.

Other types of virtualization environments have asked about the specific storage pool creation location during installation, so there's no need to set it.

In general, if you need to limit which resources cannot be overcommitted, click limit. After limiting, corresponding resources cannot be overcommitted; without limiting, corresponding resources can be overcommitted.

The limit here is for the total resource usage of this type of instance on this node, used to calculate available resources and limit instance creation.

Not recommended to modify unless you know what this setting does.

### IP Mapping Configuration (Optional)

![NAT network configuration](./images/ipt1.jpg)

![Dedicated IPv4 and IPv6 network options](./images/ipt2.jpg)

Generally doesn't need modification. Here you can set the number of port mappings, range, network configuration method, and port mapping method for each instance.

By default, instances are created with NAT-mapped public IPv4 ports. The priority of mapped IPs is: Port IP > SSH connection IP (used when port IP is not set)

If the node itself has an IPv6 subnet greater than or equal to /80 in size, change the network configuration to create instances with independent public IPv6 addresses.

Extremely, you can also create instances with only independent IPv6 addresses. Make your own choice.

Not recommended to modify the mapping method unless you know what this setting does. The default configuration is already the best configuration.

### Adding Addresses to a Pool

Select a network type that supports static allocation and save the node. Edit it again and open **IP Mapping Config**. Enter one address, CIDR, or `start IP - end IP` per line. You can mix the formats in the same address pool.

```text
192.168.1.1 - 192.168.1.100
2001:db8::1 - 2001:db8::100
```

Ranges include both endpoints and accept up to 4096 addresses each. Duplicate entries are skipped. An IPv6 submission accepts up to 5000 entries after expansion. Large CIDRs are stored as prefixes and allocated on demand. With Incus/LXD managed NAT IPv6, the node network assigns addresses. See [Networking FAQ](./oneclickvirt_qa.md) for individual public IPv6 addresses.

Enter IPv4 addresses under **IPv4 Address Pool** and click **Add to Pool**.

![IPv4 address pool with a single address, CIDR and a range](./images/ipv4-pool.jpg)

Enter IPv6 addresses in **Addresses or CIDRs** under **IPv6 Address Pool / Node Address File** and click **Save Addresses**. On Proxmox VE, the pool must fit the guest bridge subnet. Use the detection button in this section to see that subnet.

![IPv6 address pool with a single address, CIDR and a range](./images/ipv6-pool.jpg)

### Bandwidth and Traffic Configuration (Required)

![Bandwidth and traffic limits](./images/bw1.jpg)

![Traffic collection method](./images/bw2.jpg)

Simply put, this sets the maximum bandwidth for instances created on the node and the total available traffic quota. Traffic monitoring and traffic statistics are not enabled by default. The traffic cycle follows the natural month by default and resets on the 1st day of each month. You can also choose a monthly reset day in the Expiry Settings section later; if 29, 30, or 31 is selected, shorter months automatically use the last day of that month.

#### agent (Recommended)

Under **Bandwidth & Traffic**, enable traffic statistics and select **Agent** as the collection method. Save the node, open **Actions → Monitoring Management → Agent Monitoring (Recommended)**, and click **Deploy Agent**.

![Agent monitoring management](./images/monitor-agent.jpg)

After deployment completes, click **Check Agent Status**.

This works on Linux nodes with nftables or iptables and uses nftables by default. To switch to iptables or exclude traffic for specific addresses, click **Edit Config**, save your changes, and click **Sync Monitors**.

![Agent configuration and exclusions](./images/monitor-config.jpg)

Generally, custom configuration is not needed. The default configuration is sufficient for daily use.

#### pmacct (Not Recommended)

This section is for nodes still using PMAcct. For new nodes, use the Agent described above.

Enabling pmacct traffic monitoring creates a memory burden because traffic statistics data must be cached. Even after this project is heavily optimized, memory usage still grows with bandwidth, so do not enable traffic statistics if you do not have enough memory.

If traffic statistics are enabled, pay attention to the statistics mode. The default mode is the most universal. If your local performance is good enough, mainly with sufficient memory, you can choose a higher collection frequency and quantity. If performance is very poor, it is recommended to choose the last tier. Custom parameters are supported as well, but beginners should not modify them; the preset modes are sufficient.

If traffic statistics are enabled, note that the bandwidth assigned per level should not be too large. Monitoring will dynamically generate configuration files based on the assigned bandwidth. The larger the bandwidth, the more memory the monitor uses.

| Level | Instance Bandwidth | `plugin_pipe_size` | `sql_cache_entries` | Base Usage | Burst Usage |
|---:|:---:|:---:|:---:|:---:|:---|
| Low | ≤50 Mbps | 2 MB | 32 | 5~8 MB | 8~12 MB |
| Medium-Low | 51~100 Mbps | 10 MB | 64 | 10~15 MB | 15~30 MB |
| Medium | 101~200 Mbps | 25 MB | 128 | 15~20 MB | 30~50 MB |
| Medium-High | 201~500 Mbps | 50 MB | 256 | 20~30 MB | 50~80 MB |
| High | 501~1000 Mbps | 128 MB | 512 | 30~50 MB | 80~150 MB |
| Very High | 1001~2000 Mbps | 256 MB | 768 | 50~80 MB | 150~300 MB |
| Extremely High | >2000 Mbps | 512 MB | 1024 | 80~120 MB | 300~600 MB |

Traffic statistics error margin is about 0.1G deviation per 10G. NAT mapping and instances with independent IPv6 IPs are automatically handled, no manual management needed.

To stop legacy collection, open **Actions → Monitoring Management → PMAcct Monitoring (Legacy)**. Click **Disable Traffic Monitor** before turning off traffic statistics for the node. Use **Detect Traffic Monitor** to check existing monitoring.

![PMAcct legacy monitoring controls](./images/monitor-pmacct.jpg)

The traffic reset day affects current-cycle statistics, user/instance/provider traffic limit checks, and recovery queueing for instances automatically stopped because of traffic overuse. When a provider reaches its reset day, the system first clears that provider's traffic-limit state, then recalculates user and instance limits. Instances that are no longer over the limit and have no other freeze reason will automatically receive a start task.

### Level Restrictions (Required)

![Node-level resource limits](./images/level.jpg)

Five levels are preset here, and users will be filtered through this restriction configuration when applying and claiming.

During the actual instance creation process, the node-level level restrictions will be compared with the global user level resource restrictions, taking the minimum value as the user's available resource limit on the current node.

This setting is to specialize the configuration limits of instances that users of corresponding levels can create on the current node, avoiding situations where global limits are not suitable for the current node. Global limits can be set in system configuration and are generally used for user account-level resource usage restrictions.

### Expiry Settings (Optional)

![Expiry, traffic reset and check-in settings](./images/setmore1.jpg)

Expiration time:

Prevents users from continuing to operate expired nodes. Expired nodes will be automatically frozen, at which time corresponding instances will not allow any operations but will not be automatically deleted. If a node is frozen, please clean and delete it in time.

Traffic reset day:

Leave it empty to follow the natural month, which starts a new traffic cycle on the 1st day of each month. You can also set any day from 1 to 31. The system calculates the current cycle, next reset time, and traffic-overlimit recovery separately for each provider.

Instance expiration handling:

When an instance expires, it can be frozen, stopped, automatically extended, or left for cleanup according to the provider setting. If an instance was automatically stopped because it expired, a successful check-in renewal creates a start task automatically, so the administrator does not need to start it manually.

Check-in renewal:

The previous check-in renewal tab has been merged into Expiry Settings. Configure check-in availability, renewal days, consecutive check-in rewards, and related limits here. After a successful check-in extends the expiration time, the system also clears the freeze caused by expiration. If the instance was stopped only because of expiration, it enters the start queue automatically.

### Advanced Settings (Optional)

![Advanced node settings](./images/setmore2.jpg)

Task concurrency control:

Default is single-threaded serial execution. At the same time, only one add/delete/modify task (corresponding to instance creation, deletion, and reset operations) will exist.

Can be changed to multi-threaded concurrent execution, where multiple add/delete/modify tasks can exist at the same time. Only when concurrent execution is used does the concurrency number setting make sense.

Serial execution is suitable for situations where the node itself has weak performance or the platform has few users. Concurrent operation is suitable for situations where the node itself has strong performance or there are many users. Please choose the mode yourself.

Personally recommend using default settings. Concurrent execution may have boundary conditions that have not been fully tested and may have bugs.

Task polling settings:

Controls whether to enable task execution and the interval for polling to check status. Generally keep default.

Operation execution rules:

Node operation mode supports API only, SSH only, and automatic switching. By default, automatic switching mode is used. Generally, there's no need to modify unless there are special requirements.

On Proxmox VE, LXD and Incus nodes, save the node and open **Actions → Configure API**. Select **Start Configuration** and use the task history to follow its progress and view logs. When it completes, run **Health Check** again and confirm the API is online.

![Start API auto-configuration](./images/api-configuration.jpg)

Application and Claim Control:

Regular users can normally choose an operating system and specs allowed by their level. If you enable **Redeem Code Only**, open **Redemption Code Management**, click **Batch Create**, and select the node, operating system, and specs. Wait for the instances to be created before handing out their codes.

![Redemption Code Management](./images/redeem-codes.jpg)

![Batch Create Redemption Codes](./images/redeem-create.jpg)

Hardware Monitoring:

If you want to enable this feature, you must also enable agent monitoring in Monitoring Management. Without deploying the corresponding agent monitoring, hardware monitoring cannot be used. The collection interval and related parameters can be customized on the configuration edit page in Monitoring Management.

[Agent monitoring settings](#agent-recommended)

By default, the system monitors CPU, memory, and disk usage for instances over the last 24 hours, and only keeps 24 hours of data.

### Hardware Configuration (Optional)

![Incus hardware configuration](./images/hardwareconfig.jpg)

Only lxd and incus support setting default instance parameter configurations. Generally use the defaults unless you need to manually limit certain special hardware resources; otherwise, generally no modification is needed.

If you need to set the maximum percentage of CPU usage or similar parameters, the settings here can meet your requirements.

### Health Check (Required)

On the node row, open **Actions → Health Check**.

![Node actions including Health Check](./images/node-actions.jpg)

Once an SSH node passes the health check and reports its resources, regular users can see it on the application page if claiming is enabled. Agent nodes report resources when they come online.

After health check, it will display whether the corresponding type of connection status is online and will automatically detect the actual total resources of the entire machine. This total resource amount is the total resource limit for non-overcommitted creation set above.

API configuration is optional when the node uses SSH or automatic switching.

## Managing Instances

### Display Aliases

Administrators and instance owners can click the edit icon next to the name in the list or on the details page. Enter up to 128 characters or clear the field to display the original name. Search by the original name. Host identifiers, power actions, reinstallation, and SSH work as before. See `/swagger/index.html` on your controller for the API.

![Edit display alias dialog](./images/instance-alias.jpg)

### SSH File Transfer

Open the instance's SSH connection and click **File Transfer**. Go to the directory where you want to upload or download files. If an upload stops, select the same file again and choose whether to resume or start over. A file with the same name is replaced once the upload finishes.

## System Images

![System Images list](./images/images.jpg)

By default, seed data will include all available images for all virtualization environments. By default, only alpine and debian images are enabled to avoid too many available images for users.

If you need images for any system, any virtualization environment, any architecture, please search and enable them yourself, otherwise users cannot select the corresponding images.

To use a custom image, click **Add Image**. Select the node type, instance type, architecture, and operating system, then enter a direct download URL.

![Add Image form](./images/image-form.jpg)

### Installer and viewer checks

Enable the image under **System Images**. Choose the node, instance type and image in the creation form. The controller filters the choices using the node's capabilities and probes older agents and SSH nodes remotely. When the Docker volume directory is accessible, free space is measured on its filesystem.

| Selected image | What the controller does | What to do in **Web Console** |
| --- | --- | --- |
| [PVE Windows](../pve/pve_windows#panel-windows) | Attaches the ISO and creates a SATA disk. Adds UEFI and a virtual TPM for Windows 11. Can supply static IPv4 settings for selected stock x64 images. | Verify the target disk, review the license, set up your account and check networking. |
| [LXD Windows](../lxd/lxd_windows#panel-windows) or [Incus Windows](../incus/incus_windows#panel-windows) | Reuses a patched ISO or adds drivers with tools on the node. Attaches the ISO, tries the system disk first and starts the VM. | Follow Windows Setup. Confirm the disk size before bringing an offline disk online. |
| [PVE macOS](../pve/pve_macos#panel-macos) | Prepares OpenCore, UEFI, CPU settings and separate installation media. Keeps OpenCore first. | Select the boot volume. Prepare the empty target disk in Disk Utility, finish setup and check networking. |
| [Dockurr Windows](../docker/docker_windows) or [macOS](../docker/docker_macos) | Prepares persistent storage, starts the runtime and checks the local installation page. | Follow installation progress and complete any first-run prompts. |
| [ReDroid or Docker-Android](../docker/docker_android) | Sets up Binder or KVM according to the selected image. Checks the boot signal, foreground window and viewer twice. | Verify interaction. No extra viewer installation or public ADB port is needed. |
| [PVE Android-x86 or BlissOS](../pve/pve_android#panel-android) | Configures graphics and firmware, then tries the system disk before the ISO. | Select installation, verify the partition layout and boot mode, then finish setup. |
| [iOS / iDroid](../docker/docker_ios) | Checks ARM64, kernel and resources, verifies volume space and waits for firmware initialization and a decodable frame. | Test clicks and swipes. The image contains no Apple firmware. |

**Installer started** means you should check installation progress in the console. **Web console and guest display are ready** means you can open the viewer. Neither path assigns a Linux root password. Open the short-lived console link in the panel and keep its ticket private.

Adjust just the slow stage under **System Images**. Import covers downloads and repacking. Initialization covers resource creation. Guest boot covers the desktop or firmware wait. Set each limit in seconds or enter `0` for that stage's default.

## Port Management

Administrators can inspect and maintain port mapping records under **Resources > Port Management**. Node-side mappings are applied by the corresponding virtualization node. Controller forwarding is intended for tunnel access when a node has no public ingress and currently supports one TCP port per record.

![Port Mapping Management and rebuild controls](./images/portmapping-repair.jpg)

**Sync Port Mappings** previews and removes stale database records, such as mappings whose instances no longer exist. **Rebuild Forwarding** repairs the opposite direction: selected controller database records are reapplied to the node or controller. The preview separates repairable, restart-required, and skipped records. Execution requires a risk confirmation followed by entering `REBUILD` exactly.

Expand the skipped records to see why they were skipped. In the example below, the node is offline.

![Forwarding Rebuild Preview showing why a record was skipped](./images/port-rebuild-preview.jpg)

Native container runtime bindings require restarting affected running instances, which causes a brief interruption. The task verifies the actual bindings after restart and reports a clear failure when they do not match the database. This operation does not delete controller database port mapping records.

## System Configuration

General options here won't be elaborated on. There are two configurations that need special explanation.

### User Level Configuration (Required)

![System-wide user levels](./images/userlevel.jpg)

This limits the total account available resources for regular user levels.

When creating instances on corresponding nodes, this global configuration will work together with the node's own level configuration to filter and provide users with configurations that meet both conditions.

### Instance Permission Configuration (Required)

![Instance permissions by user level](./images/usercontrol.jpg)

Here you can control the minimum level required for users to perform sensitive operations. You can control the minimum user level required for instance creation, instance deletion, and instance system reset.

## Configuration File

The default system configuration is already sufficient for light usage. If advanced customization is needed, you need to modify the configuration file or modify it in the administrator interface after initialization.

https://github.com/oneclickvirt/oneclickvirt/blob/main/server/config.yaml

This is the complete initialization configuration file. Below we will explain the specific configuration items:

### auth Authentication Configuration

```yaml
auth:
    email-password: ""
    email-smtp-host: ""
    email-smtp-port: "3306"
    email-username: root
    enable-email: false
    enable-oauth2: false
    enable-public-registration: false
    enable-qq: false
    enable-telegram: false
    qq-app-id: ""
    qq-app-key: ""
    telegram-bot-token: ""
    frontend-url: ""
```

Authentication module configuration items, used to control user login and registration methods and third-party login integration.

- `email-password`: Email service authentication password, used for authentication when sending emails via SMTP
- `email-smtp-host`: SMTP server address, such as `smtp.gmail.com`
- `email-smtp-port`: SMTP server port, common ports are `25`, `465` (SSL), `587` (TLS)
- `email-username`: SMTP server login username, usually the complete email address
- `enable-email`: Whether to enable email login functionality
- `enable-oauth2`: Whether to enable OAuth2 third-party login functionality
- `enable-public-registration`: Whether to allow public registration. When disabled, only administrators can create accounts
- `enable-qq`: Whether to enable QQ login
- `enable-telegram`: Whether to enable Telegram login
- `qq-app-id`: App ID applied for on QQ Connect platform
- `qq-app-key`: App Key applied for on QQ Connect platform
- `telegram-bot-token`: Telegram Bot's API Token
- `frontend-url`: Frontend access address, needs to include protocol header (`http://` or `https://`), trailing slash is optional. OAuth2 callback address depends on this configuration

### captcha Verification Code Configuration

```yaml
captcha:
    enabled: true
    expire-time: 300
    height: 40
    length: 4
    width: 120
```

Graphic verification code generation and verification configuration, used for security verification on frontend login and registration pages.

- `enabled`: Whether to enable verification code functionality
- `expire-time`: Verification code expiration time in seconds
- `height`: Verification code image height in pixels
- `length`: Verification code character length
- `width`: Verification code image width in pixels

### mysql Database Configuration

```yaml
mysql:
    auto-create: true
    config: charset=utf8mb4&parseTime=True&loc=Local
    db-name: oneclickvirt
    engine: InnoDB
    log-mode: error
    log-zap: false
    max-idle-conns: 10
    max-lifetime: 3600
    max-open-conns: 100
    password: ""
    path: ""
    port: ""
    prefix: ""
    singular: false
    username: root
```

MySQL database connection and behavior configuration. Initialization judgment logic: when both `path` and `port` are empty, the system considers initialization is needed, and at this time the target database must be an empty database.

- `auto-create`: Whether to automatically create the database (if it doesn't exist)
- `config`: Database connection parameters, including character set, time parsing, etc.
- `db-name`: Database name
- `engine`: Database storage engine, InnoDB is recommended
- `log-mode`: Database log mode, options are `silent`, `error`, `warn`, `info`
- `log-zap`: Whether to use zap log library to record database logs
- `max-idle-conns`: Maximum number of idle connections
- `max-lifetime`: Connection maximum lifetime in seconds
- `max-open-conns`: Maximum number of open connections
- `password`: Database password
- `path`: Database server address
- `port`: Database server port
- `prefix`: Database table name prefix
- `singular`: Whether to use singular table names (default is plural)
- `username`: Database username

### quota Quota Limit Configuration

```yaml
quota:
    default-level: 1
    level-limits:
        "1":
            max-instances: 1
            max-resources:
                bandwidth: 100
                cpu: 1
                disk: 1025
                memory: 350
            max-traffic: 102400
        "2":
            max-instances: 3
            max-resources:
                bandwidth: 200
                cpu: 2
                disk: 20480
                memory: 1024
            max-traffic: 204800
        "3":
            max-instances: 5
            max-resources:
                bandwidth: 500
                cpu: 4
                disk: 40960
                memory: 2048
            max-traffic: 307200
        "4":
            max-instances: 10
            max-resources:
                bandwidth: 1000
                cpu: 8
                disk: 81920
                memory: 4096
            max-traffic: 409600
        "5":
            max-instances: 20
            max-resources:
                bandwidth: 2000
                cpu: 16
                disk: 163840
                memory: 8192
            max-traffic: 512000
```

User level and resource quota control configuration. The default unit for memory, disk, and traffic is MB.

#### Global Configuration

- `default-level`: Default level for newly registered users

#### instance-type-permissions Instance Type Permissions

Controls what operation types users of different levels can perform.

- `min-level-for-container`: Minimum user level required to create container instances
- `min-level-for-delete`: Minimum level required to perform delete operations on the regular user side
- `min-level-for-vm`: Minimum user level required to create virtual machine instances

#### level-limits Level Quota Limits

Defines the resource quota upper limits corresponding to each user level, with keys being level numbers.

Each level contains the following configurations:

- `max-instances`: Maximum number of instances this level user can create
- `max-resources`: Maximum resource limits for a single instance
  - `bandwidth`: Maximum bandwidth in Mbps
  - `cpu`: Maximum CPU cores
  - `disk`: Maximum disk space in MB
  - `memory`: Maximum memory in MB
- `max-traffic`: Maximum total traffic for this level user in MB

### zap Log Configuration

```yaml
zap:
    compress-logs: true
    director: storage/logs
    encode-level: LowercaseLevelEncoder
    format: console
    level: info
    log-in-console: false
    max-array-elements: 5
    max-backups: 15
    max-file-size: 5
    max-log-length: 2000
    max-string-length: 1000
    prefix: '[oneclickvirt]'
    retention-day: 3
    show-line: false
    stacktrace-key: stacktrace
```

Detailed configuration for system log recording, based on the zap log library.

- `compress-logs`: Whether to compress archived log files
- `director`: Log file storage directory
- `encode-level`: Log level encoding method, options are `LowercaseLevelEncoder` (lowercase), `CapitalLevelEncoder` (uppercase)
- `format`: Log output format, options are `console` (console format), `json` (JSON format)
- `level`: Log level, options are `debug`, `info`, `warn`, `error`. It's recommended to use `debug` during development and debugging, and `info` or `warn` in production environments
- `log-in-console`: Whether to output logs to console simultaneously
- `max-array-elements`: Maximum number of elements to record for array type fields
- `max-backups`: Maximum number of historical log files to retain
- `max-file-size`: Maximum size of a single log file in MB
- `max-log-length`: Maximum length of a single log entry, excess will be truncated
- `max-string-length`: Maximum recording length for string fields
- `prefix`: Log prefix identifier
- `retention-day`: Log file retention days, automatically deleted after expiration
- `show-line`: Whether to display the filename and line number of log calls
- `stacktrace-key`: Key name for stack trace information

Note: When debugging issues, `level` should be set to `debug` to obtain detailed log information.
