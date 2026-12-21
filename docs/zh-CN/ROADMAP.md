# Cloud 任务清单

[English](../ROADMAP.md) | 简体中文 · [文档目录](README.md)

**从 P0.1 开始。** 运行 `git submodule update --init --recursive` 和 `git submodule status`。[v0.4.0-dev.1 预发布版](https://github.com/philpm/HolePunch-Cloud/releases/tag/v0.4.0-dev.1)的 `vendor/holepunch` 固定在 `2286a56`，该提交还没有控制台安装命令。共享安装功能在 [HolePunch](https://github.com/philpm/HolePunch) 中继续开发。验证后同步更新中英文任务清单。

## 已有基础

- [x] 已发布单节点 Cloud 五个目标平台的原生服务端与 CLI 归档及校验文件。
- [x] 已实现分角色设置、租户隔离、邀请、可选注册、邮箱验证、密码重置、用户额度和隧道带宽分配。真实邮件服务商投递仍待验证。

## P0 · 集成客户端安装功能

- [x] 在安装功能集成前，以 `2286a56` 验证管理员和成员 CLI 接入、跨租户拒绝、设置保存后的带宽分配和重连。P0.2 仍需用评审后的安装功能复测。
- [ ] **P0.1 · 评审后更新共享核心。** 固定到包含两个安装脚本接口和控制台改动的公开 HolePunch 提交。检查 `Cargo.lock` 是否需要更新，验证从零递归克隆。共享界面、翻译、CLI 和安装脚本统一在上游修改。单独评审 [Cloud 依赖更新](https://github.com/philpm/HolePunch-Cloud/pulls)。
- [ ] **P0.2 · 验证两种角色。** 按[开发指南](DEVELOPMENT.md)和[测试指南](TESTING.md)执行 `python3 scripts/build.py` 和两套集成测试。分别用管理员和成员身份检查双语命令复制、接入码单独输入、设备绑定、隧道流量及重连。确认跨租户访问被拒绝，设置向导保留资源归属、设备绑定和额度分配。
- [ ] **P0.3 · 协调下一次预发布。** 更新双语安装指南、快速入门和更新记录。CI 和评审通过后再合入。按[发布指南](RELEASE.md)准备建议版本 `v0.4.0-dev.2`。两个脚本都使用与固定核心版本匹配的自托管版归档和校验文件。各目标平台验证公开下载后再宣布 Cloud 支持该功能。

## P1 · 小规模试用

- [x] 用[Cloud 集成测试](TESTING.md)演练合成的未标记 schema 2 数据库迁移、在线备份、本机恢复和数据库回滚。
- [ ] 开放公开注册前用真实服务商验证 SMTP。用测试账户走通邀请、注册、邮箱验证和密码重置。详见[管理员指南](ADMIN_MULTI_USER.md)。
- [ ] 在副本上演练从未标记版本的数据库迁移至 Cloud schema 4，验证异机备份恢复和回滚。按[部署指南](DEPLOYMENT.md)核对用户、配额、令牌、Noise 密钥和隧道端点。
- [ ] 验证 Linux systemd 和 Compose、公网 DNS 与 TLS、实际 TCP/UDP/HTTPS 流量和断网恢复。进行 24 小时多用户混合负载测试，检查限速效果、错误和资源占用。
- [ ] 验证后发布带版本号的镜像，测试发布版 Compose 全新部署。组织小规模试用，监控进程健康并收集接入反馈。客户数据、凭据和原始报告留在 Git 之外。

## P2 · 共享客户端体验

- [ ] 上游功能完成后，在 Cloud 验证桌面一次性接入、可选后台自启、升级和脱敏诊断。桌面打包、签名与公证由 HolePunch 统一维护。

## P3 · 路由

- [ ] 单节点验收后，配合共享核心设计节点身份、健康检查、区域选择、调度和故障切换。路由决策以实测为依据。计费、累计流量配额和独立桌面分支不在 [Cloud 范围](EDITIONS.md)内。

<!-- translation-source: docs/ROADMAP.md; source-sha256: efc7fe63083af340f43ce429618d90930f26140c21672beca403ca595c2226b2 -->
