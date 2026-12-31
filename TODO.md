<!-- CYY_SELLABLE_TODO_V1 -->
# 创易云「完整可售卖产品」商业化验收 TODO（NEW-15）

> **产品名称**：云桌面KVM虚拟化实训室管理平台（开源编排实施包）  
> **归属产品线**：2B · B1 信息中心 / 网络中心线  
> **当前阶段**：在售/已入库  
> **标准定价锚点**：T1 ¥0.1 / T2 ¥2999 / T3 ¥5999 / T4 ¥11999  
> **更新日期**：2026-12-30

## 1. 本项目当前关键缺失项（优先攻坚）
- [ ] 补齐 `.dockerignore`（严格排除 `.env`、源码草稿、`tests/`、`TODO.md` 与本地 `.db`）
- [ ] 补齐 `tests/` 后端自动化测试（覆盖核心业务接口 + 序列号激活/重放拦截）

## 2. 六大商业化可售卖标准验收清单
- **授权与核销底座**
  - [x] 集成一次性序列号守卫（`/api/license/status`、`/api/activate`、硬件指纹绑定与防重放）
  - [ ] 核对阿奇索（Agiso）SKU 映射（`NEW-15-T1` ~ `NEW-15-T4`）并实测动态发卡回调
- **无源码镜像与交付物**
  - [x] 容器化 / 安装包构建配置就绪（Dockerfile + docker-compose.yml）
  - [ ] `.dockerignore` 严格剔除源代码、密钥与内部测试文件
  - [x] 百度网盘无源码交付 5 件套上传与提取码独立校验（当前：`https://pan.baidu.com/s/1BfFKeMAAAWcxYmyPdskopA`）
- **测试、脱敏与学术合规**
  - [ ] 自动化单元测试与激活门禁测试全部通过
  - [ ] 全仓合规与隐私脱敏扫描通过（0 `.env`/密钥、0 真实校名/内网 IP、0 平台违禁词，AI 结论设人工签核闸）
- **公网演示与视觉素材**
  - [x] 4 张 `1280×800` 登录后实机脱敏截图归档
  - [ ] 1440px 淘宝主图、图文详情长图与 10s 演示视频制作完成（严禁外链与域名水印）
  - [ ] 按需接入 `cyc.yiyun.chat:8443/demo/` 只读演示大厅或 `/try` 72h 受控沙盒
- **文档与售后交接**
  - [x] `README.md`、一键部署脚本 `start.sh` 与常见排错手册完备
  - [ ] 适配 T5 云端托管（独立 HTTPS + 每日快照备份）与 T6 校本 VI/CARSI 定制接口

---

## 原有研发记录

# TODO

以下事项来自当前代码、配置和 CI 的明确缺口，按优先级整理。完成事项时应同步删除对应条目，并补充测试或验证记录。

## 高优先级

- [ ] **移除固定凭据和密钥**：`cecd.cfg`、`cecd.cfg.example`、提交的 Compose 文件和旧 README 中存在默认密码或静态密钥。改为首次部署生成或由外部环境注入，并重新检查历史配置是否已泄露。
- [ ] **收紧网络入口**：`websockify/main.go` 的 `CheckOrigin` 无条件返回 `true`，并根据 URL 中的主机和端口直接建立 TCP 连接。增加可信来源、目标主机白名单和端口范围校验。
- [ ] **限制 API 的跨域来源**：`api/src/api/__init__.py` 将 Socket.IO 的 `cors_allowed_origins` 设置为 `*`。结合 portal 和实际部署域名配置允许来源。
- [ ] **修复 Guacamole 会话列表**：`guac/cmd/guac/guac.go` 构造 `/sessions/` 结果时没有递增索引，多连接时会覆盖第一个元素；补充多连接单元测试。
- [ ] **修复 Guacamole HTTP 响应体生命周期**：`guac/cmd/guac/guac.go` 的认证检查仅在默认分支关闭响应体，成功、未授权和读取错误路径也应保证关闭。

## CI 与构建

- [ ] **统一 CI 配置文件命名**：`.gitlab-ci.yml` 仍创建和使用 `isardvdi*.cfg`，而 `build.sh` 只读取 `cecd*.cfg`；统一为当前命名并验证所有构建 job。
- [ ] **修正 CI Compose 文件引用**：配置文件名会影响 `build.sh` 生成的 Compose 文件名，但 CI 后续使用固定的 `docker-compose.$DOCKER_COMPOSE.yml`；修正配置名或改为引用实际生成文件。
- [ ] **启用 protobuf breaking check**：`.gitlab-ci.yml` 中的 `buf breaking` 仍是注释状态；确定基线仓库或版本后加入 CI。
- [ ] **明确端到端测试策略**：`.gitlab-ci.yml` 中 Selenium/Cypress job 全部被注释，虽然 `frontend/tests.sh` 和前端 E2E 配置仍存在；恢复可运行的 job，或在 CI 文档中明确暂不执行的原因。
- [ ] **统一生成文件策略**：确认 `docker-compose*.yml` 是否应纳入版本控制，并保证提交的 Compose 文件与当前 `cecd.cfg` 一致；不要让过期生成结果代表实际配置。

## 已标记的功能缺口

- [ ] **完成调度器未实现动作**：`scheduler/src/scheduler/lib/scheduler.py` 的多个动作校验路径仍返回 `Action not implemented`，补齐支持的动作或从界面隐藏未支持项。
- [ ] **补充认证错误处理**：`authentication/transport/http/http.go` 多处仍标记 `Better error handling`，统一错误响应格式、日志和对外暴露的信息。
- [ ] **补充认证 Provider 自动注册**：`authentication/authentication/authentication.go` 和 `authentication/authentication/provider/saml.go` 仍保留 Provider 自动注册 TODO。
- [ ] **完善 Hypervisor 选择策略**：`engine/engine/engine/services/lib/qcow.py` 的多个位置仍标记需要按负载、权重或随机策略改进 Hypervisor 选择。
- [ ] **增加 libvirt 操作超时**：`stats/cmd/stats/main.go` 明确标记缺少 libvirt timeout，避免采集阻塞统计服务。
- [ ] **完善预约页面刷新**：`frontend/src/store/modules/planning.js` 的 `changePlanningCurrentView` 在选择 profile 后尚未重新获取事件。
- [ ] **处理 RDP 不稳定状态**：`frontend/src/views/Rdp.vue` 对 Guacamole `UNSTABLE` 状态仍只有 TODO，应定义重试、提示或断开策略。

## 测试覆盖

- [ ] **补充 websockify 和 stats 测试**：当前未发现对应的 Go `*_test.go` 文件，至少覆盖连接校验、代理错误和采集超时场景。
- [ ] **把独立 Go 模块测试纳入 CI**：根模块、`guac/` 和 `websockify/` 需要分别执行 `go test ./...`，当前 CI 未覆盖这些命令。
- [ ] **明确 Python 测试入口**：API、Engine、Scheduler 和 Webapp 的测试形态不统一；整理可执行命令、依赖服务和测试数据，避免只依赖 Docker 镜像构建验证。
