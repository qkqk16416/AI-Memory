---
id: knowledge-doc-a82cc68a1bb7666f
type: knowledge
title: ch05
tags:
- 知识文档
- 藏经阁
- import
updated: '2026-12-30'
source: import
status: active
---
# ch05

**来源**：`C:\Users\ECCOM\Desktop\知识文档\_draft\ch05.txt`（桌面知识文档，归纳入库于 2026-12-30）

H1 第5章 依赖装配：依赖注入与工厂在服务层的落地

P 当模块边界清晰、通信有序之后，剩下的一类问题出在更细的粒度上：服务实例怎么被创建、怎么被替换、怎么在测试里被模拟。XX协同设计平台的服务层最初用全局单例管理协作服务、存储服务、权限服务，这些服务互相依赖，一旦写死成全局变量，测试时就几乎无法替换，一个小单元测试也得起动整个平台。本章看依赖注入如何反转控制方向，工厂如何收口复杂创建，以及它们如何与前端框架自带的Provider体系融合，而不是互相打架。

H2 5.1 问题：全局单例服务导致的测试困境

P 平台早期的服务层是这样的：collaborationService、storageService、authService各自是一个模块级的单例，谁需要就直接import。问题在测试时集中爆发。要测一个依赖collaborationService的模块，就不得不连带初始化storageService和authService，因为collaborationService的构造里直接new了它们。一个本应只验证几行业务逻辑的单元测试，结果要拉起整条服务链，跑起来又慢又脆，任何一处服务改动都可能让一批测试失败。

P 根源在于控制方向反了。服务实例由使用者自己创建（直接import或new），于是使用者既依赖服务的行为，又依赖服务的创建方式，两者绑死。依赖注入要做的就是把"创建"这件事从使用者手里拿走，让外部负责装配，使用者只负责声明自己需要什么。

H2 5.2 依赖注入反转控制方向

P 依赖注入的核心是：对象不再自己创建它依赖的实例，而是通过构造参数或属性由外部注入。这样对象只声明"我需要一个协作服务"，至于这个服务是真实的还是测试用的替身，由外部装配决定，对象本身不关心。

P 平台对协作服务的改造很直接：原本在构造里new依赖，改成通过构造参数接收：

CODE [
"class CollaborationService {",
"  constructor(private storage: StorageService,",
"              private auth: AuthService) {}",
"  async sync(layer: Layer) {",
"    if (!this.auth.canEdit()) return;",
"    await this.storage.save(layer);",
"  }",
"}",
]

P 测试时，storage和auth都可以是手写的轻量替身，不再需要拉起真实服务：

CODE [
"const fakeStorage = { save: async () => {} } as unknown as StorageService;",
"const fakeAuth = { canEdit: () => true } as unknown as AuthService;",
"const svc = new CollaborationService(fakeStorage, fakeAuth);",
"await svc.sync(layer);  // 无需真实存储与鉴权",
]

P 控制方向的反转带来的是可测试性的质变。服务之间的依赖关系从隐式的import变成了显式的构造参数，谁依赖谁一目了然，替换任何一个依赖都不再需要改动服务内部。代价是装配逻辑被外移了——必须有一个地方负责把这些服务按依赖顺序创建好并注入，这件事如果手写，很快会变成一长串实例化代码。这正是工厂模式要接手的地方。

H2 5.3 工厂模式收口复杂服务创建

P 当服务数量增多、依赖关系成网状时，单纯的手动注入会变得难维护。平台用一个服务工厂把创建逻辑集中收口，工厂知道每个服务需要哪些依赖，以及按什么顺序装配。一个精简的服务工厂如下：

CODE [
"class ServiceFactory {",
"  createCollaboration() {",
"    const storage = new StorageService();",
"    const auth = new AuthService();",
"    return new CollaborationService(storage, auth);",
"  }",
"}",
]

P 工厂的价值不在"封装创建"这个动作本身，而在于它让依赖图变成了一处可读、可改的定义。需要调整服务装配方式时（例如切换到测试用的内存存储），只改工厂内部，所有使用服务的代码都不动。工厂和依赖注入是配合关系：依赖注入规定了"对象不自己创建依赖"，工厂规定了"那谁来创建、怎么创建"。

P 平台进一步把工厂做成了可配置的形式，根据运行环境注入不同的服务实现：生产环境用真实的HTTP存储，测试环境用内存存储，演示环境用预置数据的假服务。切换环境只是换一个工厂配置，服务使用者完全无感。

H2 5.4 与框架Provider体系的融合

P 前端框架大多自带一套依赖提供机制：React的Context Provider、Vue的provide/inject、Angular的依赖注入框架。它们和手写的依赖注入在做同一件事——把依赖的提供和使用解耦。平台没有另起炉灶，而是把手写工厂与框架Provider衔接：工厂负责创建服务实例，Provider负责把实例向组件树下发，组件通过useContext或inject拿到服务。

P 这种衔接避免了一个常见误区：用框架Provider直接管理复杂依赖图。Provider擅长的是"在组件树中下发已创建的实例"，但不擅长"按依赖顺序创建一整套服务"。把创建逻辑塞进Provider的value计算里，很容易写成每次渲染都重建服务的反模式。平台的做法是把创建留给工厂，把下发留给Provider，各司其职：

CODE [
"const ServiceContext = createContext<ServiceContainer | null>(null);",
"",
"function ServiceProvider({ children }: PropsWithChildren) {",
"  const container = useMemo(() => new ServiceFactory().build(), []);",
"  return <ServiceContext.Provider value={container}>{children}</ServiceContext.Provider>;",
"}",
"",
"function useService() {",
"  const c = useContext(ServiceContext);",
"  if (!c) throw new Error('ServiceProvider 缺失');",
"  return c;",
"}",
]

P useService里的useMemo确保容器只创建一次，Provider只负责下发，组件只负责取用，三者的职责清晰不互相侵入。依赖注入与工厂解决的是"怎么装配"，Provider解决的是"怎么传递"，它们在平台里互补而非替代。

P 装配问题处理妥当后，剩下的挑战来自最不容易被静态结构捕捉的地方：运行时的节奏。下一章进入实时协作模块，看观察者与代理如何在不破坏响应式模型的前提下，让多人协作的渲染节奏保持可控。
