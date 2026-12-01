# Changelog

## [0.1.2](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/docmost-client-v0.1.1...docmost-client-v0.1.2) (2026-11-18)


### Features

* **client:** support Docmost 0.97.0 ([ce0c85b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ce0c85b727b2ed8c52cc73f56bc7af30ab6d56b5)), closes [#64](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/64)


### Documentation

* **client:** key Docmost support by docmost-client version ([f89ab96](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/f89ab96367d8d5cf36710f6744a881e5f5aea5e1)), closes [#64](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/64)

## [0.1.1](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/docmost-client-v0.1.0...docmost-client-v0.1.1) (2026-10-18)


### Bug Fixes

* **packaging:** link the PyPI pages to the project and list every tool ([7b4961b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/7b4961b0eb812a95d19783aed05ed1853afc2690))

## 0.1.0 (2026-10-18)


### Features

* add comment and replace-confirmation settings ([eaf8e5f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/eaf8e5f4a20a50f75596ed2ad6092507e411a9c7))
* **client:** add authenticated sync and async sessions ([ad8d932](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ad8d93275c61395c00ab51a4265bfba768fc6158))
* **client:** add guarded page writes ([4eb2096](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/4eb20964522d3647837a4052541fb8767bc77093))
* **client:** add typed read operations ([a5d6b5e](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/a5d6b5e4927ddb9a45bfc13d3d7fa34d6d89fdb5))
* **client:** edit one section of a page ([0ca8a53](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/0ca8a532af8f9553fe95aa580057913c2003ed61))
* **client:** enforce the space allowlist on every read ([e3c02f3](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/e3c02f3403f4d151e06810e0eec304f96627213f))
* **client:** keep mentions already on a page when editing it ([d608c90](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/d608c90c6e15db526fd0ee297550b917f44791fd))
* **client:** list a page outline ([927c01f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/927c01f9ced7234867dcede1e59f3407a2404799))
* **client:** list recent pages ([2cdacd0](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/2cdacd046211adf57d69aea8b5deb1b9ca25883b))
* **client:** load secure settings from environment ([ed7d639](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ed7d639fcae21d2327a3526932af6ea8ab4673d7))
* **client:** move pages within their space behind DOCMOST_ALLOW_MOVE ([98541c8](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/98541c81053590a375c6a33497774a56dc1ff812))
* **client:** read and add page comments ([49b5980](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/49b59800ae5b02b6000ef107e5142f1aa3e710da))
* **client:** splice one section of a page HTML ([e280149](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/e280149a2d2dff8bdb6b235b371a9e28838ff70f))
* make the busy window configurable and bound the clock skew ([edb3363](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/edb3363c9f2ae5fd8e7ddad36754fc57e0f25508))
* **mcp:** add move_page behind DOCMOST_ALLOW_MOVE ([ac1239f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ac1239f3bb8ae8c401e1ff94859257c717bd74ae))
* **mcp:** add outline and section edit tools ([a1b672c](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/a1b672cc23a995c9f7bfabb71994a2178aea3db1))


### Bug Fixes

* accept explicit nulls and harden local test tooling ([2d241b5](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/2d241b52601959339b17f3765456f5b9da073f7a))
* ask for replace confirmation only when content is sent ([02fb82d](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/02fb82d2c6762c6b7d3e01611e427d7df3504ef9))
* clean up review follow-ups for the tree resource, prompts and busy window ([fe6c414](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/fe6c414c80d5eab8d5e440d5f88de4553e6bab30))
* **client:** close content guard gaps found in verification ([a50a761](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/a50a7611c6a32385f31d5ff079fbb9373b38bd66))
* **client:** close mention guard bypasses and keep the busy window fail-safe ([aca7647](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/aca7647617663bd837e017bbb848d19aba3bd314))
* **client:** ignore id-less mentions when listing who a page mentions ([2c0b304](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/2c0b304022cfc82dbad7c4aa0ceb9eaab6eeb827))
* **client:** let page positions cross integer heads like Docmost ([95ad8d3](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/95ad8d3f46ad71361535f17fc40f69197bb97f6a))
* **client:** measure the busy window on Docmost's clock ([289339f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/289339ff3488a408fafdb31b85b3ae929eafbf8e))
* **client:** refuse duplicate heading ids and raw-text elements in section edits ([6e7c600](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/6e7c600d7555c28d8710e7fe69c9fbf1ed4b24c9))
* **client:** refuse section content that Docmost would let swallow the page ([325963a](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/325963aed2058a3c4d284a07e4e73f3120f5c586))
* **client:** scope recent pages and lighten comment prechecks ([e39b4ce](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/e39b4ce5134a890e8bb21d492dc98379b0db0ef4))
* **client:** treat empty secrets as unset and refuse calls after close ([0f0a6c1](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/0f0a6c1f0af6a6b396b9e8d55b8b4a9a251bb8fe))
* keep search paging and identifier arguments faithful ([fe65f45](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/fe65f45c60d109b9305a6f121a2801e5e7e192de))
* **mcp:** fail closed on blank confirmations and quote page ids ([dc5dd36](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/dc5dd367789514320051bf9f3348992789a5c4fa))
* refuse section edits when Docmost's and the local clock disagree ([1713a32](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/1713a3208b2eef8467d31ebc222ca70d635a3f39))


### Documentation

* add README, security model, and changelog ([9c2c704](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/9c2c70431251687e88e189b783a98644ec26d638))
* document section editing ([8d47b23](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/8d47b233e7cbc2820f7bd05359784f932dd994d5))
* note that reader comments need Docmost Enterprise ([75fcbc4](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/75fcbc42062595305b3301108b5b7de01d607c15))
