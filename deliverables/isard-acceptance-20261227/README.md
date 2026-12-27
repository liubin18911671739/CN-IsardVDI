# CN-IsardVDI 完整路演与验收交付包

- **验收日期**：2026-12-27
- **部署环境**：`server@100.75.203.102`（Ubuntu 22.04，24 核，125 GiB 内存，KVM）
- **部署方式**：Docker Compose `all-in-one` / `production`
- **公网访问地址（Tailscale Funnel 443）**：https://server-thinkstation-p360-tower.tailf55364.ts.net/
- **内网直达地址（可选）**：https://server-thinkstation-p360-tower.tailf55364.ts.net:19443/
- **管理员账号**：`admin` / `CnVdi@2026#Srv102`

## 交付目录

| 目录 | 内容 |
| --- | --- |
| `01-summary/` | 执行摘要、验收结论、问题与风险清单 |
| `02-test-report/` | 测试用例与结果、服务检查清单、API 测试记录 |
| `03-screenshots/` | 全流程浏览器截图（登录、桌面、模板、介质、管理员页、noVNC 查看器、Grafana） |
| `04-logs/` | 系统基线、各服务容器日志、API 测试原始 JSON、监控检查结果 |
| `05-user-guide/` | 管理员使用手册、用户使用手册、部署运维手册 |
| `06-ppt/` | 汇报 PPT 及 PDF 版本 |
| `07-appendix/` | 环境信息、配置与端口说明、复现步骤、已知问题截图 |
| `02-test-report/公网访问测试记录.md` | Tailscale Funnel 公网访问验证 |

## 验收结果概览

- **容器**：21 个 Isard 容器全部运行中；核心容器健康检查均为 healthy
- **测试用例**：35 项（30 通过、1 部分通过、3 失败、1 组未测试/需额外环境）
- **已验证核心链路**：
  - 管理员登录、JWT 鉴权
  - 本地用户创建/修改/禁用/启用/删除
  - 介质下载 → 从 ISO 创建桌面 → 启动桌面 → 浏览器 noVNC 查看器进入 TinyCore 桌面
  - 桌面停止/强制停止、模板创建、从模板创建桌面、桌面删除
  - Grafana 登录与监控仪表盘、Prometheus、Loki、cAdvisor/Node Exporter
  - Tailscale Let's Encrypt 证书与自动续期
- **验收过程中修复的问题**：
  - Engine 媒体下载线程小文件进度解析异常（`0iB`）及重启恢复时缺少 `kind` 字段
  - API 查看器 noVNC URL 缺少结尾 `/` 导致 Nginx 301 跳转丢失端口
  - 模板创建 API 返回 ID 字段修正
  - 查看器静态地址/端口配置修正为受信任 ts.net 域名 + 19443/19080
- **遗留问题**：详见 `01-summary/问题与风险清单.md`
- **现场演示资源（保留在平台中，可按需删除）**：
  - 桌面：`acceptance-demo`（TinyCore ISO 启动，当前 Stopped）
  - 模板：`acceptance-template`
  - 介质：`acceptance-tinycore`
  - 测试用户 `acceptance` 已删除，仅保留 `admin`

## 代码提交

- `e6f4cc2 fix(deploy): adapt compose for server environment and offline repository`
- `60ba0c2 fix(viewer,media): fix media download, noVNC URL and viewer configuration`
