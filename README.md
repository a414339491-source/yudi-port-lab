# yudi 移植实验室

这个项目探索在小米平板 6 Max 14（yudi / Snapdragon 8+ Gen 1）上运行 macOS。首版目标是显示可操作的桌面、支持至少一种输入，并能重启回原系统。这里公开经过测试的小工具和有证据的完成项，供移植开发参考；不提供刷机包。

## 代码用途

- `check_memory.py`：对比两份 JSON 的内存窗口。只读本地文本，不连接平板、不修改镜像。
- `observed.json`、`expected.json`：通用合成输入，不是平板地址。
- `test_memory.py`：对实际命令入口做正反测试，包括 Python 优化模式。

## 已通过的进度

| 完成项 | 通过范围 |
| --- | --- |
| BootShim 普通版和双启动版 | 两种配置完成构建 |
| yudi 基础 UEFI | 固件完成重建并枚举 55 个卷内文件 |
| 独立 UniXNU EFI 启动管理器 | 产物完成构建，配置发现与默认回退两个模拟对照通过 |
| DarwinBoot 交接 | QEMU 对照中观察到预期的接口交接及缺件拒绝 |
| 实验 XNU 原生内核和集合 | 两件完成构建、预链接与宿主解析 |
| 实验 Data 副本 | 临时副本的 APFS 只读检查通过，前后摘要一致 |
| UFS 板级参数验证 | 宿主合成测试 17/17 |
| 离线内存窗口检查器 | 实际命令入口的 3 组自动测试通过 |

上表仅登记各项实际通过的范围。证据见[公开归档索引](https://github.com/a414339491-source/yudi-evidence/blob/713d49762b929a5763e55342010b3e57e79fdbab/INDEX.md)。

## 复现首个工具

需要 Python 3.9 或更新版本，无第三方依赖。

```sh
python3 check_memory.py observed.json expected.json
python3 -m unittest -v test_memory
```

退出码：0 匹配；1 不匹配；2 输入无效。相等只代表两份输入一致，不是硬件验证。

## 许可证

本仓原创工具、示例和测试采用 [MIT 许可证](LICENSE)。链接至其他项目的资料保留各自的许可证。
