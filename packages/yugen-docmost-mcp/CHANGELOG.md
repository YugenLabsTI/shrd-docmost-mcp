# Changelog

## [0.1.4](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/yugen-docmost-mcp-v0.1.3...yugen-docmost-mcp-v0.1.4) (2026-12-01)


### Features

* **mcp:** ask before a markdown replace that would lose content ([ccc8863](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ccc88633fda8ed0e9cf994407d1d5332cc23d4c8))
* **mcp:** ask before a markdown replace that would lose content ([f5c7a8c](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/f5c7a8cdb9c3fa7378b64616e2c06bb3aed7d590)), closes [#65](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/65)
* **mcp:** list what a markdown write would lose from a page ([4c72730](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/4c72730f11fcdb4a01430d1e0f99535e13689bbc)), closes [#65](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/65)


### Bug Fixes

* **mcp:** check the page version before asking about markdown losses ([c44c6ae](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/c44c6ae57973fdcade3670686bd34f629ba64ed6)), closes [#65](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/65)


### Documentation

* **mcp:** say a lossy replace is refused unless the user is asked ([7b91c47](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/7b91c47fc7fa9f2b5b6450358f1ecfd87cc236bf)), closes [#65](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/65)

## [0.1.3](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/yugen-docmost-mcp-v0.1.2...yugen-docmost-mcp-v0.1.3) (2026-12-01)


### Bug Fixes

* **mcp:** require docmost-client 0.1.2 or later ([5071b06](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/5071b06802b81e17894f1e9059054aab32362e63))
* **mcp:** require docmost-client 0.1.2 or later ([6b196ec](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/6b196ec2bf20cf9c1b2febd9239ddc983c51e481)), closes [#73](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/73)

## [0.1.2](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/yugen-docmost-mcp-v0.1.1...yugen-docmost-mcp-v0.1.2) (2026-11-18)


### Features

* **client:** support Docmost 0.97.0 ([5f79f96](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/5f79f96747b8a4962b2419c249692178644fedd6))
* **client:** support Docmost 0.97.0 ([ce0c85b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ce0c85b727b2ed8c52cc73f56bc7af30ab6d56b5)), closes [#64](https://github.com/YugenLabsTI/shrd-docmost-mcp/issues/64)

## [0.1.1](https://github.com/YugenLabsTI/shrd-docmost-mcp/compare/yugen-docmost-mcp-v0.1.0...yugen-docmost-mcp-v0.1.1) (2026-10-18)


### Bug Fixes

* **packaging:** link the PyPI pages to the project and list every tool ([7b4961b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/7b4961b0eb812a95d19783aed05ed1853afc2690))


### Documentation

* say which settings enable the server's write tools ([884373b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/884373b5011a650fe81b1b361e9b9a25e34208c3))

## 0.1.0 (2026-10-18)


### Features

* add comment and replace-confirmation settings ([eaf8e5f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/eaf8e5f4a20a50f75596ed2ad6092507e411a9c7))
* add comment settings and recent pages ([84621c6](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/84621c632ec1f21d06a20581affb6debbdba7a5e))
* **client:** keep mentions already on a page when editing it ([52f2591](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/52f2591039615099ec8612c571668f83bee583f2))
* **client:** keep mentions already on a page when editing it ([d608c90](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/d608c90c6e15db526fd0ee297550b917f44791fd))
* configurable busy window and fail-closed clock skew ([8b5f25a](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/8b5f25ac65d8165c80c2b7519c150fbc75185738))
* Docmost MCP server and client MVP (tracker) ([57de93f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/57de93f18c40cd28e43676459f106f772d527d34))
* local audit log, report and agent summary (tracker) ([d5d824f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/d5d824f01b2abdd0aec60807dbbd81ad614ae337))
* make the busy window configurable and bound the clock skew ([edb3363](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/edb3363c9f2ae5fd8e7ddad36754fc57e0f25508))
* MCP block 1 — comments, recent pages, replace confirmation (tracker) ([7ef09cd](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/7ef09cd9d5d1f13f647d1d647fa2af383b18d3df))
* MCP resources and prompts (tracker) ([288cfed](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/288cfedcd3e038097be4a58b3cb1d1be73c9eba9))
* **mcp:** add a local audit log that records calls without content ([400ea30](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/400ea30fa8297dd72ba108b6a86ed66aacaaea17))
* **mcp:** add a local audit log that records calls without content ([501cffb](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/501cffbe55c216eb19b64dd62ea7fb44728d2c99))
* **mcp:** add comment, recent-page tools and replace confirmation ([c8324ce](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/c8324ce94e06fea70f3c0dbf77833bb2a8c623ec))
* **mcp:** add comment, recent-page tools and replace confirmation ([b651325](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/b65132506bb4c26255c7b5f7f7b57d47b4470208))
* **mcp:** add generic prompts and team prompts from DOCMOST_PROMPTS_DIR ([92b6bc8](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/92b6bc81cb260245de8d3a7cc31b06bf5e4f47b9))
* **mcp:** add generic prompts and team prompts from DOCMOST_PROMPTS_DIR ([ff38656](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ff38656b911157b3f862a41045e919c349ada634))
* **mcp:** add move_page behind DOCMOST_ALLOW_MOVE ([04cc495](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/04cc4953236c7fb5e057f3802cb66a84dc1b31f8))
* **mcp:** add move_page behind DOCMOST_ALLOW_MOVE ([ac1239f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ac1239f3bb8ae8c401e1ff94859257c717bd74ae))
* **mcp:** add outline and section edit tools ([88a257a](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/88a257ae712b096e8802f5455143779f056db4a2))
* **mcp:** add outline and section edit tools ([a1b672c](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/a1b672cc23a995c9f7bfabb71994a2178aea3db1))
* **mcp:** add the audit report command for operators ([00ae678](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/00ae67892a08afca2173dd668dc219dd622df55c))
* **mcp:** audit every tool call and add the operator report ([12ed8d5](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/12ed8d514af665555773e213fe66fb6cb663d749))
* **mcp:** audit every tool call through the tool guard ([0e77711](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/0e77711f3030f415e681ce430315a16a22b4ab02))
* **mcp:** expose pages, space trees and recent pages as resources ([a1373b8](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/a1373b8e6a1b514fe8c1aaeb1bfd25cfe0cfe1b9))
* **mcp:** expose pages, space trees and recent pages as resources ([fcf5127](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/fcf5127849a30278c7c4b983b951c2badc17b3fb))
* **mcp:** let the agent summarize the audit log when exposed ([b11c87b](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/b11c87bc4ddedd6d6f116c3bda2b912fe18b4607))
* **mcp:** serve Docmost tools over stdio ([9cbbb58](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/9cbbb585a6d9c9562f28bc83409c3d1b25c6fe89))
* **mcp:** serve Docmost tools over stdio ([3349c42](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/3349c4263c3e9de6de10874215d0ba3262131edb))
* move_page behind DOCMOST_ALLOW_MOVE (tracker) ([9e13166](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/9e131669b590ac1660c0f940003619962ebf0b82))
* section editing follow-ups (tracker) ([6f19297](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/6f19297e4daf73cd0109322320b6a1cb50780205))
* section-level page editing (tracker) ([02371dc](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/02371dcabb26a16320f5614a069fcfcc1d3b7540))


### Bug Fixes

* accept explicit nulls and harden local test tooling ([2d241b5](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/2d241b52601959339b17f3765456f5b9da073f7a))
* ask for replace confirmation only when content is sent ([02fb82d](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/02fb82d2c6762c6b7d3e01611e427d7df3504ef9))
* block 1 review follow-ups ([03fd789](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/03fd7899652548e396f7896506e7298af9f817e0))
* clean up review follow-ups for the tree resource, prompts and busy window ([fe6c414](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/fe6c414c80d5eab8d5e440d5f88de4553e6bab30))
* **client:** close mention guard bypasses and keep the busy window fail-safe ([aca7647](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/aca7647617663bd837e017bbb848d19aba3bd314))
* **client:** harden the mention guard and busy window; tests and docs ([109c12a](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/109c12aa476ba56a5aad7534a9b6e28fcb6523f1))
* **client:** let page positions cross integer heads like Docmost ([0d3963e](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/0d3963ec43bb3dd1e321eea6f334b80c11d1b76f))
* **client:** let page positions cross integer heads like Docmost ([95ad8d3](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/95ad8d3f46ad71361535f17fc40f69197bb97f6a))
* **client:** measure the busy window on Docmost's clock ([289339f](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/289339ff3488a408fafdb31b85b3ae929eafbf8e))
* **client:** refuse section content that Docmost would let swallow the page ([325963a](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/325963aed2058a3c4d284a07e4e73f3120f5c586))
* **client:** splicer rules and busy window on Docmost's clock ([e9b8c02](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/e9b8c029ed898f4514c44ae651154a04d4706699))
* keep search paging and identifier arguments faithful ([fe65f45](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/fe65f45c60d109b9305a6f121a2801e5e7e192de))
* **mcp:** complete short audit writes and fail when none progress ([3d9d11e](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/3d9d11ee82ea4ba37b3f4c3955f851845871e136))
* **mcp:** fail closed on blank confirmations and quote page ids ([dc5dd36](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/dc5dd367789514320051bf9f3348992789a5c4fa))
* **mcp:** keep audit records clean and the report robust ([54f903c](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/54f903c1df41a9a79b1cd60e2fa55e62358f9254))
* **mcp:** reject names with trailing newlines and keep TOML errors free of file text ([20d42f7](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/20d42f70e8f500e4e6e7f053051dfcbd0aeab878))
* refuse section edits when Docmost's and the local clock disagree ([1713a32](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/1713a3208b2eef8467d31ebc222ca70d635a3f39))
* review follow-ups for the tree resource, prompts and busy window ([45fcebb](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/45fcebb4c841cbfed1f5b6c782f28a911896b893))


### Documentation

* add README, security model, and changelog ([ca6fcef](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/ca6fcefffb04f5102696df51b8b454538e7e70f7))
* add README, security model, and changelog ([9c2c704](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/9c2c70431251687e88e189b783a98644ec26d638))
* document section editing ([8d47b23](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/8d47b233e7cbc2820f7bd05359784f932dd994d5))
* note that reader comments need Docmost Enterprise ([75fcbc4](https://github.com/YugenLabsTI/shrd-docmost-mcp/commit/75fcbc42062595305b3301108b5b7de01d607c15))
