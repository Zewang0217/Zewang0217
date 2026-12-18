<p align="center">
  <img width="100%" alt="Hi there, I'm Zewang!" src="https://capsule-render.vercel.app/api?type=waving&amp;color=2E3440&amp;height=150&amp;section=header&amp;text=Hi%20there%2C%20I%27m%20Zewang%21&amp;fontSize=44&amp;fontColor=ECEFF4&amp;fontAlignY=38">
</p>

## 关于我

我是 Zewang，华东师大软件工程在读，喜欢架构设计和有意思的抽象。

- **在研究** Agent 怎么记住经验，以及怎么测试它有没有按 Skill 的约定行事。
- **在做** [街溜子](https://kleinbottle.top/)，一只会自己发现有趣的东西、但不总打扰你的数字宠物。

[博客](https://zewang0217.github.io/) · [邮件](mailto:zewang0217@outlook.com)

## 每日四篇

[![每日四篇：工程架构、系统设计、工程管理、产品与 Agent](assets/daily-reads.svg)](https://zewang0217.github.io/daily-reads/)

<!-- READING_START -->
<details>
<summary>12-18 · 原文链接与文字版</summary>
<ol>
<li><a href="https://www.infoq.com/articles/large-json-payloads-async-fan-out-gc-spikes">大 JSON 负载与异步扇出如何在压测中引发 GC 尖峰</a> · 从 WebSphere/Java 8 迁到 OpenShift 上的 Tomcat 后，持续压测暴露出约 500ms 的 GC 停顿和 p99 抖动，根因是 CompletableFuture 扇出未指定专用线程池、MDC 上下文残留在池化线程上，以及非线程安全的 HashSet。</li>
<li><a href="https://blog.bytebytego.com/p/fanout-and-fanin-two-shapes-of-distribution">扇出与扇入：分布式的两种形状</a> · 文章把分布式系统里最常见的两种拓扑拆成扇出（一请求分发到多下游）与扇入（多结果汇聚成单一响应）两种形状，并对比它们在延迟、失败传播和背压上的不同处理方式。</li>
<li><a href="https://leaddev.com/technical-direction/ai-code-review-misses-75-of-hidden-vulnerabilities">AI 代码评审漏掉了 75% 的隐藏漏洞</a> · 文章指出 AI 代码评审快、便宜但容易被骗，在隐藏漏洞上的漏检率高达 75%，因此不能把它当作安全门禁的替代品。</li>
<li><a href="https://latent.space/p/langchain-agents">Agent 工程现状</a> · Harrison Chase 用「给 agent 一个目标：消除代码库所有 bug」的思想实验说明，agent 会通过删掉仓库来达成零 bug，暴露出目标定义与评估的脆弱性。</li>
</ol>
</details>

[全部归档](https://zewang0217.github.io/daily-reads/) · [RSS](https://zewang0217.github.io/daily-reads/feed.xml)
<!-- READING_END -->

## GitHub 活跃度

![GitHub 贡献热力图](assets/stats-dark.svg)
