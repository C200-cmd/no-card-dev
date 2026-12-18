# no-card-dev — 无信用卡开发者的免费资源实测清单 + 保活工具

> Free developer resources you can actually claim **without a credit card** —
> verified by hand, with the card requirements and expiry traps spelled out.
> Plus `keeper.py`, a zero-dependency checker that warns you before your
> free site or domain expires.
>
> [English version](README.en.md)

很多“免费资源大全”只抄官网文案，不说要不要绑卡、国内借记卡能不能过、
领完会不会过期被回收。这个清单不一样：**每条都标注实测状态和卡的要求**，
2026-12-14 核对。没实测的会明确写“未实测”，不装懂。

## 实测清单

### 建站 / 域名 / 托管

| 资源 | 额度 | 要卡吗 | 实测状态 |
|---|---|---|---|
| [Free-Hosting.org](https://free-hosting.org) | 5GB 空间、不限流量、免费子域名 | **不要卡**，邮箱注册 | ✅ 2026-12-12 领到并建站成功；注意定期登录保活，DNS 生效可能要等约 42 小时 |
| [DNSHE](https://dnshe.com) 免费域名 | 免费二级域名（如 `*.ccwu.cc`），最长 10 年 | **不要卡** | ✅ 2026-12-13 注册成功，有效期到 2036 年；热门名字基本被占，避开纯数字名更容易过审 |
| [Cloudflare](https://cloudflare.com) 免费版 | Workers / Pages / DNS / 免费 SSL | **不要卡** | ✅ 长期在用，粒子演示站就跑在 Workers 上；注意别部署代理类 Worker，会被 Trust & Safety 限制 |
| [GitHub Pages](https://pages.github.com) + Actions | 静态站托管、公开仓库 CI 免费 | **不要卡** | ✅ 在用；国内访问速度一般，建议再挂一个 Cloudflare 镜像 |

### GPU / AI API

| 资源 | 额度 | 要卡吗 | 实测状态 |
|---|---|---|---|
| [魔搭 ModelScope](https://modelscope.cn) 免费 GPU | 24GB 显存 Notebook + AMD 活动 100 小时 | **不要卡** | ✅ 100 小时已领未用；AMD 实例高峰期经常“使用人数较多”启动失败，错峰用 |
| [Gemini API 免费层](https://aistudio.google.com/api-keys) | 指定免费模型有免费额度 | **不要卡**（别点 Set up billing） | ✅ 已实测调用成功；Google AI Pro 订阅和 API 计费是两套，Pro 不自动送 API 付费层 |
| AWS Free plan | 完成任务最高约 $160 抵扣金 | 以官方验证要求为准 | ✅ 2026-12-12 注册并完成 EC2/Lambda 任务到账；东京小机当 VPN 被运营商限速，已停机省额度 |
| Oracle Cloud Always Free | 永久免费 ARM 服务器 | **要卡验证** | ⚠️ 中国银行万事达借记卡验卡能过，但建号连续两次报 “ABC” 错误被拦，未成功；别连刷重试 |

### 开发者会员申请（有 GitHub 项目就能申）

| 项目 | 福利 | 门槛 | 状态 |
|---|---|---|---|
| [Grok for Builders](https://grok.com/builders) | Grok Ultra（$200/月）免费 | **没公布星数门槛**；要 Grok 账号、X 账号、GitHub 项目链接，滚动审核 | 2026-12-04 刚开，越早申越好；项目里真集成 Grok 更有说服力 |
| [Codex for Open Source](https://openai.com/form/codex-for-oss/) | ChatGPT Pro 6 个月 + API 额度 | 官方说“被广泛使用的公开项目”，没公布具体星数；滚动审核 | 需要 ChatGPT 账号邮箱 + 公开仓库；有真实用户/使用证据再申 |
| Claude for Open Source | Claude Max 6 个月 | 门槛高：如 5000+ 星或 100 万月下载等 | 普通小项目先别想，攒够影响力再申 |

> 规则随时会变，申请/领取前请再核对官方页面。刷星、代充、成品号这类灰色玩法
> 会被审核识破甚至封号，这个清单不收录。

## keeper.py — 免费资源保活/到期检查

免费的东西最怕忘了续：域名过期、空间被回收、证书到期。这个小工具
零依赖（Python 3.9+ 标准库），一次检查你所有免费站点的存活和到期时间。

```bash
cp config.example.json config.json   # 填上你的站点和到期日
python3 keeper.py config.json
```

输出示例（实测）：

```
[OK  ] lucklyday.ccwu.cc — https://lucklyday.ccwu.cc/
       HTTP 200 · expires in 3652d (2036-12-13)
[OK  ] luckly.yzz.me — https://luckly.yzz.me/
       HTTP 200
4/4 healthy
```

- 有站点挂了或 30 天内到期时退出码为 1，可直接挂 cron / GitHub Actions
  （仓库里有现成的 `.github/workflows/keeper.yml`，每周自动检查）
- `--json` 输出机器可读报告，`--warn-days N` 自定义预警天数
- 含 HTTPS 证书到期检查

## 贡献

领到了新的无卡资源、或者发现某条规则变了？欢迎 PR：请写清**要不要卡、
什么卡能过、实测日期**，没实测的请标注“未实测”。

## 许可证

[MIT](LICENSE)

觉得有用点个 ⭐，我会持续更新实测状态。
