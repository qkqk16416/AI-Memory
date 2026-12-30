---
id: knowledge-doc-b98991802a5d7e32
type: knowledge
title: ch04
tags:
- 知识文档
- 藏经阁
- import
updated: '2026-12-30'
source: import
status: active
---
# ch04

**来源**：`C:\Users\ECCOM\Desktop\知识文档\_draft\ch04.txt`（桌面知识文档，归纳入库于 2026-12-30）

H1 第4章 插件化扩展：策略与职责链在插件市场中的应用

P XX协同设计平台的插件市场是扩展性压力最集中的地方。平台允许第三方开发者为画布添加新工具、新图元、新导出格式，理论上插件数量可以无限增长。问题随之而来：核心代码如何在不被无限分支淹没的前提下，承载这些源源不断的扩展。本章回到插件市场，看策略模式如何把"按类型分支"收编成"按策略替换"，再看职责链如何把"顺序化处理"收编成一条可控的处理链，最后说清这两种模式在插件场景里各自的边界。

H2 4.1 问题：插件配置中的if-else膨胀

P 插件市场最早的实现方式是注册表加分支判断。每个插件在加载时向一个全局注册表登记自己的类型，核心代码在需要处理某种插件时，用switch或一连串if去查找对应的处理逻辑。插件类型只有三五种时这套机制还能运转，但平台开放后短短几个月内插件类型增长到二十多种，核心代码里出现了长达几十行的switch，每加一种插件就要往这个switch里塞一个case，漏改一处就导致某类插件无法被正确加载或导出。

P 更麻烦的是分支之间还互相依赖。某些插件的加载需要先校验权限，再拉取配置，最后注入到画布；另一些插件则跳过权限直接注入。这些差异最初用嵌套的if-else表达，很快就读不懂了。核心代码本应保持稳定，却因为扩展而不断膨胀，这违背了扩展性的初衷。

H2 4.2 策略模式收口插件加载逻辑

P 策略模式的核心是把"同一种行为的不同实现"封装成可替换的策略对象，调用方只依赖统一的策略接口，不再关心具体是哪个实现。落到插件加载场景，就是为每种插件定义一个加载策略，核心代码只调用统一的load接口，由具体策略决定怎么加载。

P 先定义所有加载策略共享的接口：

CODE [
"interface PluginLoader {",
"  type: string;",
"  load(plugin: PluginDescriptor): Promise<PluginInstance>;",
"}",
]

P 然后为不同插件类型分别实现策略，核心代码用一个注册表把它们管理起来，按类型查找，而不是用switch硬编码：

CODE [
"const loaders = new Map<string, PluginLoader>();",
"function registerLoader(loader: PluginLoader) {",
"  loaders.set(loader.type, loader);",
"}",
"async function loadPlugin(plugin: PluginDescriptor) {",
"  const loader = loaders.get(plugin.type);",
"  if (!loader) throw new Error(`未知插件类型: ${plugin.type}`);",
"  return loader.load(plugin);",
"}",
]

P 新增一种插件类型，只要实现PluginLoader并调用registerLoader注册，核心加载逻辑完全不动。switch被一张策略表取代，分支从代码里消失了，取而代之的是可独立演进的策略对象。策略模式在这里解决的正是"同一行为有多种实现"的扩展问题，它的代价是把分支从编译期搬到了运行期的注册表，换来的是核心代码的稳定。

H2 4.3 职责链处理插件拦截与顺序

P 策略模式解决了"怎么加载"的替换问题，但插件加载还有另一类需求：顺序化的拦截处理。一个插件请求进来，可能要先经过权限校验，再经过配置补全，再经过依赖检查，最后才真正加载。这些步骤有先后，且每个步骤都可能中断后续流程。用嵌套if-8表达这种顺序处理会迅速失控，而职责链模式正是为这类"按顺序、可中断"的处理设计的。

P 职责链把每个处理步骤封装成一个处理器，处理器要么自己处理请求，要么把它交给链条上的下一个处理器。平台对插件加载的拦截链定义如下：

CODE [
"interface Handler {",
"  setNext(h: Handler): Handler;",
"  handle(ctx: PluginContext): Promise<PluginContext | null>;",
"}",
"",
"abstract class AbstractHandler implements Handler {",
"  private next: Handler | null = null;",
"  setNext(h: Handler) { this.next = h; return h; }",
"  async handle(ctx: PluginContext) {",
"    const ok = await this.check(ctx);",
"    if (!ok) return null;",
"    return this.next ? this.next.handle(ctx) : ctx;",
"  }",
"  protected abstract check(ctx: PluginContext): Promise<boolean>;",
"}",
]

P 每个具体处理器只需实现自己的check逻辑，链条的组装在运行期完成：

CODE [
"const chain = new PermissionHandler();",
"chain.setNext(new ConfigHandler()).setNext(new DependencyHandler());",
"const ctx = await chain.handle(pluginContext);",
]

P 这套结构让处理顺序变得显式且可重组。需要调整校验顺序时，只改链条的组装方式，不改任何处理器内部逻辑；需要新增一个校验环节时，实现一个新的Handler并插入链条即可。更重要的是，任何一步校验失败都能干净地中断整个流程，而不需要层层return和状态标记。

H2 4.4 落地后的扩展性收益

P 策略与职责链的组合让插件市场在两个维度上获得了扩展性。横向看，新增插件类型只需注册新的加载策略，核心代码不动；纵向看，调整加载前的校验流程只需重组职责链，处理器不动。这种正交的扩展能力，正是插件市场能从三五种插件增长到几十种而不失控的关键。

P 但模式同样带来了它特有的成本。策略模式把分支移到运行期，意味着策略注册的时序变得关键——如果某个策略在需要时还没注册，错误只在运行时才暴露，而非编译期。团队为此在启动阶段加入了策略完整性校验，确保所有声明的插件类型都有对应加载器，把一部分运行期错误提前到启动期。职责链则让调用链路变长，调试时需要沿着链条逐个排查，平台在处理器里加入了日志埋点来缓解这个问题，但这同样是在用可观测性弥补链式调用的不直观。

P 策略与职责链解决的是"可替换"与"可顺序化"两类不同的扩展问题，它们在插件市场里配合得很好，但并不意味着所有扩展场景都需要这两层。平台内部那些类型固定、流程简单的扩展，仍然用朴素的函数调用处理，没有强行套上策略表和职责链。模式服务于问题，而不是反过来。下一章我们会把视角从扩展转向装配，看依赖注入与工厂如何处理服务实例的创建与替换。
