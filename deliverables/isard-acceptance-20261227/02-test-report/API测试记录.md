# API 测试记录

所有请求均通过 Portal HTTPS：`https://server-thinkstation-p360-tower.tailf55364.ts.net:19443`。原始响应见 `04-logs/api/*.json`。

## 1. 基础读取接口

| 接口 | 状态 | 说明 |
| --- | --- | --- |
| POST `/authentication/login` | 200 | 返回 JWT（380 字节） |
| GET `/api/v3/user` | 200 | admin 用户信息 |
| GET `/api/v3/user/config` | 200 | 前端配置 |
| GET `/api/v3/user/desktops` | 200 | 桌面列表 |
| GET `/api/v3/user/templates` | 200 | 模板列表 |
| GET `/api/v3/hypervisors` | 200 | Hypervisor 列表，包含 viewer 配置 |
| GET `/api/v3/admin/users` | 200 | 用户列表 |
| GET `/api/v3/admin/categories` | 200 | Default 分类 |
| GET `/api/v3/admin/groups` | 200 | Default group |
| GET `/api/v3/admin/storage` | 200 | 磁盘记录（含 deleted/ready） |
| GET `/api/v3/storage/ready` | 200 | 桌面/模板磁盘目录 |
| GET `/api/v3/media` | 200 | 媒体列表 |
| GET `/api/v3/media/installs` | 200 | 内置 virt-install profiles |
| GET `/api/v3/stats` | 200 | 平台统计 |
| GET `/api/v3/stats/categories` | 200 | 分类统计 |
| GET `/api/v3/stats/categories/limits` | 200 | 配额统计 |
| GET `/api/v3/stats/categories/deployments` | 200 | 部署统计 |
| GET `/api/v3/hypervisors/status` | 400 | 需参数（记录为参数要求，不视为缺陷） |
| GET `/api/v3/hypervisors/gpus` | 400 | 需参数（同上） |
| GET `/api/v3/admin/templates` | 500 | **缺陷**：ApiUsers 缺少 TemplatesAllowed |
| GET `/api/v3/user/templates/allowed/desktop` | 500 | **缺陷**：query_filter 未赋值 |
| GET `/api/v3/hypervisor` | 404 | 该路径不存在（正确为 /hypervisors） |

## 2. 用户生命周期接口

| 用例 | 接口 | 状态 |
| --- | --- | --- |
| 创建本地用户 | POST `/api/v3/admin/user` | 200 |
| 管理员列表验证 | GET `/api/v3/admin/users` | 200 |
| 新用户登录 | POST `/authentication/login` | 200 |
| 新用户身份 | GET `/api/v3/user` | 200 |
| 错误密码 | POST `/authentication/login` | 401 |
| 更新用户信息 | PUT `/api/v3/admin/user/<id>` | 200 |
| 禁用用户（切换 active） | PUT `/api/v3/admin/user/<id>` | 200 |
| 禁用后登录 | POST `/authentication/login` | 403 |
| 重新启用 | PUT `/api/v3/admin/user/<id>` | 200 |
| 启用后登录 | POST `/authentication/login` | 200 |
| 删除用户 | DELETE `/api/v3/admin/user` | 200 |

原始响应：`04-logs/api/api-user-lifecycle.json`。

## 3. 媒体与桌面生命周期接口

| 步骤 | 接口 | 状态 | 关键结果 |
| --- | --- | --- | --- |
| 创建 ISO 媒体 | POST `/api/v3/media` | 200 | 生成媒体 ID `25716772-...` |
| 下载媒体 | POST `/api/v3/media/download/<id>` | 200 | 状态 Downloading → 修复后 Downloaded 100% |
| 从 ISO 创建桌面 | POST `/api/v3/desktop/from/media` | 200 | 桌面 ID `9ac1cc44-...` |
| 启动桌面 | GET `/api/v3/desktop/start/<id>` | 200 | Started，detail=Event received: Booted |
| 获取 noVNC 查看器 | GET `/api/v3/desktop/<id>/viewer/browser-vnc` | 200 | 返回 viewer URL + cookie，可在浏览器显示 TinyCore 桌面 |
| 获取 SPICE 查看器 | GET `/api/v3/desktop/<id>/viewer/browser-spice` | 200 | 返回 spice-web-client URL |
| 获取 native SPICE 文件 | GET `/api/v3/desktop/<id>/viewer/file-spice` | 200 | 返回 .vv 配置 |
| 停止桌面 | GET `/api/v3/desktop/stop/<id>` | 200 | 进入 Shutting-down，TinyCore 未响应 ACPI，需 `virsh destroy` |
| 创建模板 | POST `/api/v3/template` | 200 | 数据库生成模板 `acceptance-template` |
| 从模板创建桌面 | POST `/api/v3/persistent_desktop` | 200 | 生成 `acceptance-from-template` |
| 删除桌面 | DELETE `/api/v3/desktop/<id>` | 200 | 经 DeletingDomainDisk 后从列表移除 |
| VPN 配置下载 | GET `/api/v3/user/vpn/wireguard/linux` | 500 | **缺陷/未配置** |

原始响应：`api-media-create.json`、`api-media-retry.json`、`api-desktop-start.json`、`api-desktop-start-fixed.json`、`api-template-test.json`、`api-desktop-from-template.json`、`api-cleanup-tests.json`。
