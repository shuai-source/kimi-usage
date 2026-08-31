# kimi-usage

一条命令查看 **Kimi for Coding（Kimi Code）套餐**的用量：周配额、5 小时窗口额度、重置时间、限流状态。

> 起因：把师兄给的 Kimi API Key 接入 ZCode 后找不到看用量的地方。折腾一圈发现这类 key 的用量不在 Moonshot 开放平台看板里，而是走 `api.kimi.com/coding` 的隐藏接口。这个仓库就是那次排查的沉淀。

## 快速开始

```bash
# 方式一：直接用 key 查
set KIMI_API_KEY=sk-kimi-xxxx   # PowerShell 用 $env:KIMI_API_KEY="sk-kimi-xxxx"
python kimi_usage.py

# 方式二：如果你在用 ZCode 并已配置好 Kimi key，脚本会自动从
# %USERPROFILE%\.zcode\v2\config.json 里读取，直接运行即可
python kimi_usage.py

# 看原始数据
python kimi_usage.py --json
```

想让 cmd 里敲 `kimi` 就能查：把 `kimi.bat` 和 `kimi_usage.py` 放在同一目录，然后把该目录加入 PATH（或直接把这两个文件丢进已在 PATH 里的目录，比如 Python 的 `Scripts\` 目录）。

输出示例：

```
Kimi for Coding 用量  （会员等级: LEVEL_INTERMEDIATE）
====================================================
周配额   🟢 ██████████░░░░░░░░░░  51.0%  已用 51 / 100，剩 49
         重置于 08-31 23:09（47小时1分后）
5小时 窗口 🔴 ████████████████████ 100.0%  已用 100 / 100
         重置于 08-30 01:09（1小时1分后）

⚠ 当前处于限流状态（窗口额度用尽），等待重置或购买加油包。
```

## 排查笔记（经验总结）

### 1. 先分清你手里的 key 是哪一类

| key 前缀 | 体系 | 用量在哪看 |
|---|---|---|
| `sk-kimi-xxx` | **Kimi Code**（Coding Plan 会员套餐） | 本工具 / Kimi Code 控制台 / Kimi App 设置→订阅和发票→我的额度 |
| `sk-xxx` | Kimi 开放平台（platform.kimi.com，按量付费） | 开放平台控制台用量看板、余额接口 |

两套体系不互通，用开放平台的方法查 Coding Plan 的 key 会一无所获——这是最常见的坑。

### 2. 用量接口（非公开文档）

```
GET https://api.kimi.com/coding/v1/usages
Authorization: Bearer <sk-kimi-xxx>
User-Agent: KimiCLI/1.6        # 关键：不带这个 UA 会返回 404
```

返回的 JSON 里：

- `usage`：周配额（`limit`/`used`/`remaining`/`resetTime`），从订阅日起每 7 天重置，**未用完不累积**
- `limits[]`：滚动时间窗（常见为 5 小时窗口），即使周额度充足，窗口打满也会触发限流（`limited: true`）
- `parallel.limit`：同一账号的最大并发请求数（实测 20）
- `GET /coding/v1/me` 还可以拿到账号的会员等级（如 `LEVEL_INTERMEDIATE`，会员等级名 Andante / Moderato / Allegretto / Allegro 对应 ¥49/99/199/699 档位）

### 3. 5 小时窗口和周额度怎么换算

两套限制是**独立计数**，单位并不相同。实测：5 小时窗口打满一次，周额度大约只消耗一半。也就是说：

- 打满一次 5 小时窗口 ≈ 消耗约 50% 周额度
- 一周内连续两次打满窗口 ≈ 周额度耗尽，要等周重置

日常使用大概率先撞 5 小时窗口（等 5 小时就好）；周上限才是硬伤。

### 4. 多 key、多设备

- 一个账号可以在 Kimi Code 控制台创建多个 API Key，**所有 key 共享同一个额度池**（别人分给你的 key 和你自己的 key 是互相挤占的）
- 单个 key 没有设备数限制，多台电脑同时用没问题，只要不超过并发上限

### 5. 安全提醒

`sk-kimi-` key 不仅能调用模型，还能通过 `/me` 查到账号主人的信息（昵称、手机尾号）。**不要把 key 提交进仓库或发给不信任的人**——本仓库脚本只从本地环境变量/配置读 key，不会打印或上传。

## 依赖

Python 3.8+，零第三方依赖（只用标准库）。

## License

MIT
